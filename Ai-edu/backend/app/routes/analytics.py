"""Analytics routes API"""
from fastapi import APIRouter, HTTPException
from typing import Optional, List
from app.services.analytics_service import AnalyticsService
from bson.objectid import ObjectId

router = APIRouter(prefix="/analytics", tags=["Analytics"])
analytics_service = AnalyticsService()


@router.get("/student/{student_id}")
async def get_student_analytics(student_id: str):
    """Get comprehensive analytics for a student"""
    try:
        analytics = analytics_service.calculate_student_analytics(student_id)
        return analytics
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/comparative")
async def get_comparative_analytics(exam: str = "JEE Mains"):
    """Get comparative analytics across all students"""
    try:
        analytics = analytics_service.get_comparative_analytics(exam)
        return analytics
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/topics/difficulty")
async def get_topic_difficulty(topics: Optional[str] = None):
    """Get difficulty distribution for topics"""
    try:
        topic_list = topics.split(',') if topics else None
        analysis = analytics_service.get_topic_difficulty_analysis(topic_list)
        return analysis
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
