"""Analytics service for tracking student performance"""
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from bson.objectid import ObjectId
from app.core.database import Database


class AnalyticsService:
    """Service for analytics and performance tracking"""
    
    def __init__(self):
        self.db = Database.get_database()
        self.results_collection = self.db['test_results']
        self.students_collection = self.db['students']
    
    def calculate_student_analytics(self, student_id: str) -> Dict:
        """Calculate comprehensive analytics for a student"""
        
        # Get all test results for student
        results = list(self.results_collection.find({'student_id': student_id}))
        
        if not results:
            return {
                'total_tests': 0,
                'average_score': 0,
                'average_accuracy': 0,
                'subject_performance': {},
                'topic_performance': {},
                'performance_trend': [],
                'weak_topics': [],
                'strong_topics': []
            }
        
        # Calculate metrics
        total_tests = len(results)
        total_score = sum(r.get('score', 0) for r in results)
        average_score = total_score / total_tests if total_tests > 0 else 0
        
        average_accuracy = sum(r.get('accuracy', 0) for r in results) / total_tests if total_tests > 0 else 0
        
        # Subject performance
        subject_performance = self._calculate_subject_performance(results)
        
        # Topic performance
        topic_performance = self._calculate_topic_performance(results)
        
        # Performance trend (last 10 tests)
        performance_trend = self._calculate_performance_trend(results[-10:])
        
        # Identify weak and strong topics
        weak_topics = self._identify_weak_topics(topic_performance, threshold=60)
        strong_topics = self._identify_strong_topics(topic_performance, threshold=80)
        
        # Update student record
        self.students_collection.update_one(
            {'_id': ObjectId(student_id)},
            {
                '$set': {
                    'total_tests_taken': total_tests,
                    'average_score': average_score,
                    'weak_topics': weak_topics,
                    'strong_topics': strong_topics
                }
            }
        )
        
        return {
            'total_tests': total_tests,
            'average_score': round(average_score, 2),
            'average_accuracy': round(average_accuracy, 2),
            'subject_performance': subject_performance,
            'topic_performance': topic_performance,
            'performance_trend': performance_trend,
            'weak_topics': weak_topics,
            'strong_topics': strong_topics
        }
    
    def _calculate_subject_performance(self, results: List[dict]) -> Dict[str, float]:
        """Calculate performance by subject"""
        subject_scores = {}
        for result in results:
            for subject, score in result.get('subject_scores', {}).items():
                if subject not in subject_scores:
                    subject_scores[subject] = []
                subject_scores[subject].append(score)
        
        # Calculate averages
        return {subject: round(sum(scores) / len(scores), 2) for subject, scores in subject_scores.items()}
    
    def _calculate_topic_performance(self, results: List[dict]) -> Dict[str, Dict]:
        """Calculate performance by topic"""
        topic_performance = {}
        
        # For each result, calculate topic-wise accuracy
        for result in results:
            answers = result.get('answers', [])
            for answer in answers:
                question_id = answer.get('question_id')
                is_correct = answer.get('is_correct', False)
                
                # Get question to find topic
                try:
                    question = self.db['questions'].find_one({'_id': ObjectId(question_id)})
                    if question:
                        topic = question.get('topic', 'Unknown')
                        if topic not in topic_performance:
                            topic_performance[topic] = {'correct': 0, 'total': 0}
                        
                        topic_performance[topic]['total'] += 1
                        if is_correct:
                            topic_performance[topic]['correct'] += 1
                except:
                    pass
        
        # Calculate accuracies
        return {
            topic: round(data['correct'] / data['total'] * 100, 2) if data['total'] > 0 else 0
            for topic, data in topic_performance.items()
        }
    
    def _calculate_performance_trend(self, recent_results: List[dict]) -> List[Dict]:
        """Calculate performance trend"""
        trend = []
        for i, result in enumerate(recent_results, 1):
            trend.append({
                'test_number': i,
                'score': result.get('score', 0),
                'accuracy': result.get('accuracy', 0),
                'date': result.get('created_at', datetime.utcnow()).isoformat()
            })
        return trend
    
    def _identify_weak_topics(self, topic_performance: Dict[str, float], threshold: float = 60) -> List[str]:
        """Identify topics where accuracy is below threshold"""
        return [topic for topic, accuracy in topic_performance.items() if accuracy < threshold]
    
    def _identify_strong_topics(self, topic_performance: Dict[str, float], threshold: float = 80) -> List[str]:
        """Identify topics where accuracy is above threshold"""
        return [topic for topic, accuracy in topic_performance.items() if accuracy >= threshold]
    
    def get_comparative_analytics(self, exam: str = "JEE Mains") -> Dict:
        """Get comparative analytics across all exams"""
        all_results = list(self.results_collection.find({}))
        
        if not all_results:
            return {'average_score': 0, 'total_tests': 0}
        
        return {
            'average_score': round(sum(r.get('score', 0) for r in all_results) / len(all_results), 2),
            'total_tests': len(all_results),
            'average_accuracy': round(sum(r.get('accuracy', 0) for r in all_results) / len(all_results), 2)
        }
    
    def get_topic_difficulty_analysis(self, topics: Optional[List[str]] = None) -> Dict:
        """Analyze difficulty of topics"""
        query = {}
        if topics:
            query['topic'] = {'$in': topics}
        
        questions = self.db['questions'].find(query)
        difficulty_dist = {}
        
        for q in questions:
            topic = q.get('topic', 'Unknown')
            difficulty = q.get('difficulty', 'Unknown')
            
            if topic not in difficulty_dist:
                difficulty_dist[topic] = {}
            if difficulty not in difficulty_dist[topic]:
                difficulty_dist[topic][difficulty] = 0
            
            difficulty_dist[topic][difficulty] += 1
        
        return difficulty_dist
