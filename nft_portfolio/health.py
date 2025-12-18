from django.http import JsonResponse
from mongoengine.connection import get_db


def health_check(request):
    """Health check endpoint to verify Django and MongoDB connection"""
    try:
        # Test MongoDB connection
        db = get_db()
        db.command('ping')
        
        return JsonResponse({
            'status': 'OK',
            'message': 'Service is healthy',
            'database': 'connected'
        }, status=200)
    except Exception as e:
        return JsonResponse({
            'status': 'ERROR',
            'message': 'Service is unhealthy',
            'database': 'disconnected',
            'error': str(e)
        }, status=503)
