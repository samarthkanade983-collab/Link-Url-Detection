from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import PyPDF2
import re
import urllib.parse
from urllib.parse import urlparse
import tldextract
import json
from datetime import datetime
import os
import logging
import base64
import math
import requests
import sqlite3

# ── ML imports (graceful fallback if not installed) ──────────────────────────
try:
    import numpy as np
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.preprocessing import StandardScaler
    import pickle
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)
app.secret_key = os.environ.get("SESSION_SECRET", "linksniff_secret_key")

# ── Paths ─────────────────────────────────────────────────────────────────────
base_dir = os.path.dirname(os.path.abspath(__file__))
DB_DIR   = os.path.join(base_dir, 'db')
ML_DIR   = os.path.join(base_dir, 'ml')
log_dir  = os.path.join(base_dir, 'logs')

for d in [DB_DIR, ML_DIR, log_dir]:
    os.makedirs(d, exist_ok=True)

DB_PATH    = os.path.join(DB_DIR, 'history.db')
MODEL_PATH = os.path.join(ML_DIR, 'phishing_model.pkl')

# ── Database ──────────────────────────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    # Create table if it doesn't exist
    conn.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp        TEXT    NOT NULL,
            pdf_name         TEXT,
            url              TEXT    NOT NULL,
            risk_percentage  INTEGER NOT NULL,
            ai_score         REAL,
            features         TEXT    NOT NULL
        )
    ''')
    # Migrate old schema: add ai_score column if not present
    cols = [row[1] for row in conn.execute("PRAGMA table_info(history)").fetchall()]
    if 'ai_score' not in cols:
        conn.execute('ALTER TABLE history ADD COLUMN ai_score REAL')
        logger.info("Migrated DB: added ai_score column.")
    if 'pdf_name' not in cols:
        conn.execute('ALTER TABLE history ADD COLUMN pdf_name TEXT')
        logger.info("Migrated DB: added pdf_name column.")
    conn.commit()
    conn.close()
    logger.info("Database initialised.")

init_db()

def log_to_db(url, risk_percentage, features, pdf_name=None, ai_score=None):
    """Persist a scan result to SQLite."""
    try:
        conn = get_db()
        conn.execute(
            '''INSERT INTO history (timestamp, pdf_name, url, risk_percentage, ai_score, features)
               VALUES (?,?,?,?,?,?)''',
            (
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                pdf_name,
                url,
                risk_percentage,
                ai_score,
                json.dumps({k: bool(v) for k, v in features.items()})
            )
        )
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"DB write error: {e}")

# ── AI Model ──────────────────────────────────────────────────────────────────
# Feature order must stay consistent
FEATURE_KEYS = [
    'ip_address', 'url_length', 'tiny_url', 'at_symbol', 'redirecting',
    'prefix_suffix', 'sub_domains', 'https', 'favicon', 'port',
    'https_domain', 'request_url', 'anchor', 'links', 'sfh',
    'mailto', 'iframes', 'suspicious_tld', 'special_chars', 'encoded_chars',
    'brand_impersonation', 'numeric_domain', 'suspicious_keywords',
    'free_hosting_abuse', 'malicious_file_download', 'high_entropy_domain',
    'google_safe_browsing_flagged'
]

_model  = None
_scaler = None

def _build_training_data():
    """
    Generate synthetic training data based on known phishing patterns.
    In production, replace with a real labelled dataset.
    """
    np.random.seed(42)
    n = 2000
    X, y = [], []

    # Phishing samples (label=1) — high-risk feature combos
    for _ in range(n // 2):
        row = [0] * len(FEATURE_KEYS)
        # Always trigger multiple high-weight features
        row[0]  = np.random.choice([0, 1], p=[0.4, 0.6])   # ip_address
        row[1]  = np.random.choice([0, 1], p=[0.3, 0.7])   # url_length
        row[3]  = np.random.choice([0, 1], p=[0.7, 0.3])   # at_symbol
        row[11] = np.random.choice([0, 1], p=[0.2, 0.8])   # request_url
        row[17] = np.random.choice([0, 1], p=[0.3, 0.7])   # suspicious_tld
        row[20] = np.random.choice([0, 1], p=[0.2, 0.8])   # brand_impersonation
        row[22] = np.random.choice([0, 1], p=[0.2, 0.8])   # suspicious_keywords
        row[24] = np.random.choice([0, 1], p=[0.5, 0.5])   # malicious_file_download
        row[25] = np.random.choice([0, 1], p=[0.4, 0.6])   # high_entropy_domain
        X.append(row)
        y.append(1)

    # Benign samples (label=0) — mostly clean
    for _ in range(n // 2):
        row = [0] * len(FEATURE_KEYS)
        row[7]  = np.random.choice([0, 1], p=[0.9, 0.1])   # https (missing https)
        row[1]  = np.random.choice([0, 1], p=[0.8, 0.2])   # url_length
        row[13] = np.random.choice([0, 1], p=[0.7, 0.3])   # links
        X.append(row)
        y.append(0)

    return np.array(X), np.array(y)

def load_or_train_model():
    global _model, _scaler
    if not ML_AVAILABLE:
        return

    if os.path.exists(MODEL_PATH):
        try:
            with open(MODEL_PATH, 'rb') as f:
                bundle = pickle.load(f)
                _model  = bundle['model']
                _scaler = bundle['scaler']
            logger.info("AI model loaded from disk.")
            return
        except Exception as e:
            logger.warning(f"Could not load model: {e}. Retraining…")

    logger.info("Training AI model…")
    X, y = _build_training_data()
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    model = RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42)
    model.fit(X_scaled, y)

    with open(MODEL_PATH, 'wb') as f:
        pickle.dump({'model': model, 'scaler': scaler}, f)

    _model  = model
    _scaler = scaler
    logger.info("AI model trained and saved.")

def ai_predict(features: dict) -> float:
    """Return AI phishing probability (0–100). Falls back to -1 if unavailable."""
    if not ML_AVAILABLE or _model is None:
        return -1.0
    try:
        vec = np.array([[int(bool(features.get(k, 0))) for k in FEATURE_KEYS]])
        vec_scaled = _scaler.transform(vec)
        prob = _model.predict_proba(vec_scaled)[0][1]   # probability of phishing
        return round(prob * 100, 1)
    except Exception as e:
        logger.error(f"AI predict error: {e}")
        return -1.0

# Kick off model loading at startup
load_or_train_model()

# ── Feature Extraction Helpers ────────────────────────────────────────────────
def calculate_entropy(text):
    if not text:
        return 0
    entropy = 0
    for x in set(text):
        p_x = float(text.count(x)) / len(text)
        entropy -= p_x * math.log2(p_x)
    return entropy

SAFE_BROWSING_API_KEY = os.environ.get("SAFE_BROWSING_API_KEY")

def check_safe_browsing(url):
    if not SAFE_BROWSING_API_KEY:
        return None
    try:
        api_url = f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={SAFE_BROWSING_API_KEY}"
        payload = {
            "client": {"clientId": "linksniff", "clientVersion": "1.0.0"},
            "threatInfo": {
                "threatTypes": ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE", "POTENTIALLY_HARMFUL_APPLICATION"],
                "platformTypes": ["ANY_PLATFORM"],
                "threatEntryTypes": ["URL"],
                "threatEntries": [{"url": url}]
            }
        }
        response = requests.post(api_url, json=payload, headers={"Content-Type": "application/json"}, timeout=5)
        if response.status_code == 200:
            result = response.json()
            if "matches" in result:
                return result["matches"]
        return None
    except Exception as e:
        logger.error(f"Safe Browsing API error: {e}")
        return None

# ── URL Analysis ──────────────────────────────────────────────────────────────
def analyze_url(url):
    if not url.startswith(('http://', 'https://')):
        url = 'http://' + url

    parsed   = urlparse(url)
    extracted = tldextract.extract(url)

    weights = {
        'ip_address': 4.0, 'url_length': 1.0, 'tiny_url': 2.5, 'at_symbol': 2.5,
        'redirecting': 2.0, 'prefix_suffix': 2.0, 'sub_domains': 2.0, 'https': 2.0,
        'favicon': 0.8, 'port': 2.5, 'https_domain': 2.5, 'request_url': 3.0,
        'anchor': 1.5, 'links': 1.2, 'sfh': 2.2, 'mailto': 1.8, 'iframes': 2.0,
        'suspicious_tld': 4.0, 'special_chars': 2.5, 'encoded_chars': 2.5,
        'brand_impersonation': 4.5, 'numeric_domain': 2.0, 'suspicious_keywords': 3.0,
        'free_hosting_abuse': 3.5, 'malicious_file_download': 4.0,
        'high_entropy_domain': 3.0, 'google_safe_browsing_flagged': 8.0
    }

    suspicious_tlds = {
        'tk','ml','ga','cf','gq','pw','xyz','top','work','party','date',
        'stream','racing','win','buzz','cam','icu','cc','ru','loan','fit',
        'download','shop','gdn','bid','country','xin','wang','su','cn','tokyo'
    }
    suspicious_keywords = {
        'security','update','verify','authentication','confirm','account',
        'banking','subscription','password','login','signin','secure','claim',
        'support','billing','resolve','invoice','wallet','crypto','recovery'
    }
    common_brands = {
        'paypal','apple','microsoft','amazon','google','facebook','netflix',
        'bank','chase','wells-fargo','bofa','citibank','metamask','binance','coinbase'
    }
    free_hosts = {
        'github.io','firebaseapp.com','netlify.app','vercel.app','wixsite.com',
        'weebly.com','blogspot.com','pages.dev','web.app','000webhostapp.com'
    }
    malicious_extensions = {
        '.exe','.scr','.zip','.rar','.lnk','.js','.vbs','.msi','.bat','.cmd','.cpl','.pif'
    }

    domain_entropy      = calculate_entropy(parsed.netloc)
    path_lower          = parsed.path.lower()
    has_malicious_file  = any(path_lower.endswith(ext) or f'{ext}?' in path_lower for ext in malicious_extensions)
    is_free_hosting     = any(host in parsed.netloc.lower() for host in free_hosts)
    contains_phish_terms = any(kw in url.lower() for kw in suspicious_keywords) or any(b in url.lower() for b in common_brands)
    free_hosting_abuse  = is_free_hosting and contains_phish_terms
    sb_matches          = check_safe_browsing(url)
    safe_browsing_flagged = bool(sb_matches)

    features = {
        'ip_address':       bool(re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$', parsed.netloc)),
        'url_length':       len(url) > 75,
        'tiny_url':         len(url) < 25 and any(s in url.lower() for s in ['bit.ly','tinyurl','t.co','goo.gl','is.gd','buff.ly','adf.ly','ow.ly']),
        'at_symbol':        '@' in parsed.netloc,
        'redirecting':      '//' in parsed.path or 'redirect' in url.lower() or 'forward' in url.lower(),
        'prefix_suffix':    '-' in parsed.netloc or any(c.isdigit() for c in parsed.netloc.split('.')[0]),
        'sub_domains':      len(extracted.subdomain.split('.')) > 2 or len(parsed.netloc.split('.')) > 3,
        'https':            parsed.scheme != 'https',
        'favicon':          'favicon' in url.lower() or 'icon' in parsed.path.lower(),
        'port':             bool(parsed.port) and parsed.port not in {80, 443},
        'https_domain':     'https' in parsed.netloc or 'ssl' in parsed.netloc,
        'request_url':      any(req in url.lower() for req in ['request','login','signin','account','verify','secure','update','confirm']),
        'anchor':           '#' in url or 'javascript:' in url.lower(),
        'links':            'link' in url.lower() or 'url' in url.lower() or 'click' in url.lower(),
        'sfh':              'about:blank' in url or 'javascript:void' in url or 'data:' in url,
        'mailto':           'mailto:' in url or 'mail' in parsed.path.lower(),
        'iframes':          'iframe' in url.lower() or 'frame' in url.lower(),
        'suspicious_tld':   extracted.suffix in suspicious_tlds,
        'special_chars':    bool(re.search(r'[<>{}\\[\\]\\^~`]', url)) or url.count('-') > 3,
        'encoded_chars':    '%' in url and bool(re.search(r'%[0-9a-fA-F]{2}', url)),
        'brand_impersonation': any(b in parsed.netloc.lower() for b in common_brands)
                               and not any(f'.{b}.' in url.lower() for b in common_brands)
                               and not parsed.netloc.endswith(f'.{extracted.domain}.{extracted.suffix}'),
        'numeric_domain':   sum(c.isdigit() for c in parsed.netloc) > 3,
        'suspicious_keywords': any(kw in url.lower() for kw in suspicious_keywords),
        'free_hosting_abuse': free_hosting_abuse,
        'malicious_file_download': has_malicious_file,
        'high_entropy_domain': domain_entropy > 4.2,
        'google_safe_browsing_flagged': safe_browsing_flagged
    }

    # Heuristic scoring
    risk_score = 0
    max_score  = 0
    for feature, value in features.items():
        w = weights.get(feature, 0.75)
        if value:
            risk_score += w
        max_score += w

    # Dangerous combos
    combos = [
        ('ip_address',         'request_url',        5.0),
        ('suspicious_tld',     'brand_impersonation', 6.5),
        ('encoded_chars',      'special_chars',       4.0),
        ('brand_impersonation','request_url',         5.5),
        ('tiny_url',           'suspicious_tld',      4.0),
        ('ip_address',         'suspicious_keywords', 5.0),
        ('brand_impersonation','special_chars',       5.0),
        ('suspicious_tld',     'request_url',         4.0),
        ('encoded_chars',      'brand_impersonation', 5.0),
        ('suspicious_keywords','brand_impersonation', 6.0),
        ('suspicious_tld',     'suspicious_keywords', 5.0),
        ('ip_address',         'encoded_chars',       5.0),
        ('tiny_url',           'request_url',         4.5),
        ('special_chars',      'suspicious_keywords', 4.0),
    ]
    for a, b, bonus in combos:
        if features[a] and features[b]:
            risk_score += bonus
    if features['free_hosting_abuse']:
        risk_score += 5.0
    if features['malicious_file_download']:
        risk_score += 6.0
    if features['high_entropy_domain'] and features['suspicious_tld']:
        risk_score += 5.0

    risk_percentage = min(100, int((risk_score / max_score) * 100)) if max_score else 0
    if safe_browsing_flagged:
        risk_percentage = 100

    # AI score
    ai_score = ai_predict(features)

    # Blend heuristic + AI (60/40 when AI is available)
    if ai_score >= 0:
        blended = int(0.6 * risk_percentage + 0.4 * ai_score)
        risk_percentage = min(100, blended)

    return features, risk_percentage, ai_score

# ── PDF Extraction ────────────────────────────────────────────────────────────
def extract_urls_from_pdf(pdf_file):
    urls = []
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\(\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'

        for page_num, page in enumerate(pdf_reader.pages):
            # From annotations
            if "/Annots" in page:
                try:
                    annots = page["/Annots"]
                    if hasattr(annots, "get_object"):
                        annots = annots.get_object()
                    for annot in annots:
                        obj = annot.get_object()
                        if obj.get("/Subtype") == "/Link" and "/A" in obj:
                            action = obj["/A"].get_object()
                            if action.get("/S") == "/URI":
                                uri = action.get("/URI")
                                if uri:
                                    if hasattr(uri, "get_object"):
                                        uri = uri.get_object()
                                    if isinstance(uri, bytes):
                                        uri = uri.decode('utf-8', errors='ignore')
                                    uri = str(uri).strip()
                                    if uri and not any(u['url'] == uri and u['page'] == page_num for u in urls):
                                        urls.append({'url': uri, 'page': page_num})
                except Exception as e:
                    logger.warning(f"Annotation error page {page_num}: {e}")

            # From text
            text = page.extract_text() or ''
            for found in re.findall(url_pattern, text):
                u = found.strip()
                if not any(x['url'] == u and x['page'] == page_num for x in urls):
                    urls.append({'url': u, 'page': page_num})

    except Exception as e:
        logger.error(f"PDF extraction error: {e}")
    return urls

# ── Weighted risk across multiple URLs ───────────────────────────────────────
def calculate_weighted_risk(url_risks):
    if not url_risks:
        return 0
    high   = [r for r in url_risks if r >= 40]
    medium = [r for r in url_risks if 25 <= r < 40]
    low    = [r for r in url_risks if r < 25]
    score  = 0
    if high:   score += (sum(high)   / len(high))   * 1.2
    if medium: score += (sum(medium) / len(medium)) * 0.8
    if low:    score += (sum(low)    / len(low))    * 0.4
    return min(100, int(score))

# ── Routes ────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/pdf-viewer')
def pdf_viewer():
    return render_template('pdf-viewer.html')

@app.route('/url-scanner')
def url_scanner():
    return render_template('url-scanner.html')

@app.route('/history')
def history_page():
    return render_template('history.html')

@app.route('/static/<path:path>')
def serve_static(path):
    return send_from_directory('static', path)

# ── /analyze ──────────────────────────────────────────────────────────────────
@app.route('/analyze', methods=['POST'])
def analyze_pdf():
    # PDF file upload
    if 'pdf' in request.files:
        pdf_file = request.files['pdf']
        if not pdf_file.filename.lower().endswith('.pdf'):
            return jsonify({'error': 'File must be a PDF'}), 400
        try:
            urls_with_pages = extract_urls_from_pdf(pdf_file)
            if not urls_with_pages:
                return jsonify({'risk_percentage': 0, 'features': {}, 'detected_urls': [], 'url_analysis': []})

            url_analysis = []
            pdf_name = pdf_file.filename
            for url_obj in urls_with_pages:
                url  = url_obj['url']
                page = url_obj['page']
                features, risk, ai_score = analyze_url(url)
                url_analysis.append({'url': url, 'page': page, 'risk_percentage': risk, 'ai_score': ai_score, 'features': features})
                # Save ALL scanned URLs to DB (not just suspicious ones)
                log_to_db(url, risk, features, pdf_name=pdf_name, ai_score=ai_score)

            weighted_risk       = calculate_weighted_risk([a['risk_percentage'] for a in url_analysis])
            all_detected_features = {}
            for a in url_analysis:
                for k, v in a['features'].items():
                    if v:
                        all_detected_features[k] = True

            return jsonify({'success': True, 'risk_percentage': weighted_risk,
                            'features': all_detected_features, 'url_analysis': url_analysis})
        except Exception as e:
            logger.error(f"PDF analysis error: {e}")
            return jsonify({'error': str(e)}), 500

    # Single URL JSON
    elif request.json and 'url' in request.json:
        url = request.json['url']
        try:
            features, risk_percentage, ai_score = analyze_url(url)
            # Save ALL scanned URLs to DB
            log_to_db(url, risk_percentage, features, ai_score=ai_score)
            return jsonify({'success': True, 'risk_percentage': risk_percentage,
                            'ai_score': ai_score, 'features': features, 'url': url})
        except Exception as e:
            logger.error(f"URL analysis error: {e}")
            return jsonify({'error': str(e)}), 500

    return jsonify({'error': 'No PDF file or URL provided'}), 400

# ── /analyze-pdf-data (base64) ────────────────────────────────────────────────
@app.route('/analyze-pdf-data', methods=['POST'])
def analyze_pdf_data():
    try:
        data = request.json
        if 'pdfData' not in data:
            return jsonify({'error': 'No PDF data provided'}), 400

        pdf_bytes    = base64.b64decode(data['pdfData'].split(',')[1])
        temp_path    = os.path.join(log_dir, 'temp_upload.pdf')
        pdf_name     = data.get('fileName', 'upload.pdf')

        with open(temp_path, 'wb') as f:
            f.write(pdf_bytes)

        with open(temp_path, 'rb') as pdf_file:
            urls_with_pages = extract_urls_from_pdf(pdf_file)

        try:
            os.remove(temp_path)
        except Exception:
            pass

        if not urls_with_pages:
            return jsonify({'risk_percentage': 0, 'features': {}, 'detected_urls': [], 'url_analysis': []})

        url_analysis = []
        for url_obj in urls_with_pages:
            url  = url_obj['url']
            page = url_obj['page']
            features, risk, ai_score = analyze_url(url)
            url_analysis.append({'url': url, 'page': page, 'risk_percentage': risk, 'ai_score': ai_score, 'features': features})
            log_to_db(url, risk, features, pdf_name=pdf_name, ai_score=ai_score)

        weighted_risk         = calculate_weighted_risk([a['risk_percentage'] for a in url_analysis])
        all_detected_features = {}
        for a in url_analysis:
            for k, v in a['features'].items():
                if v:
                    all_detected_features[k] = True

        return jsonify({'success': True, 'risk_percentage': weighted_risk,
                        'features': all_detected_features, 'url_analysis': url_analysis})

    except Exception as e:
        logger.error(f"PDF data analysis error: {e}")
        return jsonify({'error': str(e)}), 500

# ── /get-history (from SQLite) ────────────────────────────────────────────────
@app.route('/get-history', methods=['GET'])
def get_history():
    try:
        limit  = int(request.args.get('limit', 100))
        offset = int(request.args.get('offset', 0))

        conn = get_db()
        rows = conn.execute(
            'SELECT * FROM history ORDER BY id DESC LIMIT ? OFFSET ?',
            (limit, offset)
        ).fetchall()

        total_row = conn.execute('SELECT COUNT(*) FROM history').fetchone()
        total     = total_row[0]

        high   = conn.execute('SELECT COUNT(*) FROM history WHERE risk_percentage >= 70').fetchone()[0]
        medium = conn.execute('SELECT COUNT(*) FROM history WHERE risk_percentage >= 40 AND risk_percentage < 70').fetchone()[0]
        low    = conn.execute('SELECT COUNT(*) FROM history WHERE risk_percentage < 40').fetchone()[0]

        # By date
        date_rows  = conn.execute("SELECT substr(timestamp,1,10) as d, COUNT(*) as c FROM history GROUP BY d").fetchall()
        by_date    = {r['d']: r['c'] for r in date_rows}

        # Feature frequency
        feature_stats = {}
        all_features  = conn.execute('SELECT features FROM history').fetchall()
        for row in all_features:
            try:
                fdict = json.loads(row['features'])
                for k, v in fdict.items():
                    if v:
                        feature_stats[k] = feature_stats.get(k, 0) + 1
            except Exception:
                pass

        conn.close()

        history = []
        for row in rows:
            try:
                features = json.loads(row['features'])
            except Exception:
                features = {}
            history.append({
                'id':              row['id'],
                'timestamp':       row['timestamp'],
                'pdf_name':        row['pdf_name'],
                'url':             row['url'],
                'risk_percentage': row['risk_percentage'],
                'ai_score':        row['ai_score'],
                'features':        features
            })

        return jsonify({
            'history': history,
            'total':   total,
            'statistics': {
                'total_scans': total,
                'high_risk':   high,
                'medium_risk': medium,
                'low_risk':    low,
                'by_date':     by_date
            },
            'feature_stats': feature_stats
        })

    except Exception as e:
        logger.error(f"History fetch error: {e}")
        return jsonify({'error': str(e)}), 500

# ── /history/delete ───────────────────────────────────────────────────────────
@app.route('/history/delete/<int:entry_id>', methods=['DELETE'])
def delete_history_entry(entry_id):
    try:
        conn = get_db()
        conn.execute('DELETE FROM history WHERE id = ?', (entry_id,))
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ── /history/clear ────────────────────────────────────────────────────────────
@app.route('/history/clear', methods=['DELETE'])
def clear_history():
    try:
        conn = get_db()
        conn.execute('DELETE FROM history')
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'History cleared.'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ── /ai-status ────────────────────────────────────────────────────────────────
@app.route('/ai-status', methods=['GET'])
def ai_status():
    return jsonify({
        'ml_available':  ML_AVAILABLE,
        'model_loaded':  _model is not None,
        'model_path':    MODEL_PATH,
        'feature_count': len(FEATURE_KEYS)
    })

# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
