import pytest
from django.test import Client
from mongoengine.connection import get_db


@pytest.mark.django_db
def test_health_endpoint():
    """Test that health endpoint returns OK"""
    client = Client()
    response = client.get('/health/')
    
    assert response.status_code == 200
    data = response.json()
    assert data['status'] == 'OK'
    assert data['database'] == 'connected'


def test_mongodb_connection():
    """Test that MongoEngine connects successfully to the nft database"""
    try:
        db = get_db()
        # Ping the database
        result = db.command('ping')
        assert result['ok'] == 1.0
        
        # Verify database name
        assert db.name == 'nft'
    except Exception as e:
        pytest.fail(f"MongoDB connection failed: {str(e)}")
