"""MongoDB database connection and management"""
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError
from contextlib import contextmanager
from typing import Optional
from app.core.config import settings


class Database:
    """MongoDB database connection manager"""
    
    client: Optional[MongoClient] = None
    db = None
    
    @classmethod
    def connect(cls):
        """Establish MongoDB connection"""
        try:
            cls.client = MongoClient(settings.MONGODB_URL, serverSelectionTimeoutMS=5000)
            cls.db = cls.client[settings.DATABASE_NAME]
            # Verify connection
            cls.client.admin.command('ping')
            print("✓ MongoDB connected successfully")
        except ServerSelectionTimeoutError as e:
            print(f"✗ Failed to connect to MongoDB: {e}")
            raise
    
    @classmethod
    def disconnect(cls):
        """Close MongoDB connection"""
        if cls.client:
            cls.client.close()
            print("✓ MongoDB disconnected")
    
    @classmethod
    def get_database(cls):
        """Get database instance"""
        if cls.db is None:
            cls.connect()
        return cls.db


# Initialize collections
def init_collections():
    """Initialize database collections and indexes"""
    db = Database.get_database()
    
    # Create collections
    collections = [
        'questions',
        'tests',
        'students',
        'test_results',
        'users',
        'topics',
        'analytics'
    ]
    
    for collection_name in collections:
        if collection_name not in db.list_collection_names():
            db.create_collection(collection_name)
            print(f"✓ Created collection: {collection_name}")
    
    # Create indexes
    db['questions'].create_index([('subject', 1), ('topic', 1), ('difficulty', 1)])
    db['questions'].create_index([('exam', 1), ('year', 1)])
    db['test_results'].create_index([('student_id', 1), ('test_id', 1)])
    db['students'].create_index([('email', 1)], unique=True)
    
    print("✓ Indexes created")
