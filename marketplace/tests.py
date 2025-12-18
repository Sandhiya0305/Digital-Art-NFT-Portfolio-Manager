from django.test import TestCase
from rest_framework.test import APIClient
from users.models import User
from artworks.models import Artwork
from .models import Listing


class MarketplaceTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.seller = User(username='seller', email='seller@example.com', age=25)
        self.seller.set_password('testpass123')
        self.seller.save()
        
        self.buyer = User(username='buyer', email='buyer@example.com', age=30)
        self.buyer.set_password('testpass123')
        self.buyer.save()

    def test_create_listing(self):
        login_response = self.client.post('/api/users/login/', {
            'username': 'seller',
            'password': 'testpass123'
        })
        token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        artwork = Artwork(
            title='Test Art',
            description='Test',
            image_url='http://example.com/art.jpg',
            creator=self.seller,
            owner=self.seller,
            is_published=True
        )
        artwork.save()

        data = {
            'artwork_id': str(artwork.id),
            'starting_bid': 100.0
        }
        response = self.client.post('/api/marketplace/listings/', data)
        self.assertEqual(response.status_code, 201)

    def test_place_bid(self):
        # Create artwork and listing
        artwork = Artwork(
            title='Test Art',
            description='Test',
            image_url='http://example.com/art.jpg',
            creator=self.seller,
            owner=self.seller,
            is_published=True
        )
        artwork.save()

        listing = Listing(
            artwork=artwork,
            seller=self.seller,
            starting_bid=100.0,
            current_bid=100.0
        )
        listing.save()

        # Login as buyer
        login_response = self.client.post('/api/users/login/', {
            'username': 'buyer',
            'password': 'testpass123'
        })
        token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        data = {'amount': 150.0}
        response = self.client.post(f'/api/marketplace/listings/{listing.id}/bid/', data)
        self.assertEqual(response.status_code, 200)
