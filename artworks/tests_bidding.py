from django.test import TestCase
from rest_framework.test import APIClient
from users.models import User
from artworks.models import Artwork, ArtworkImage, Bid
from users.models_notification import Notification


class BiddingTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        
        # Clean up
        User.objects(username__in=['seller', 'bidder1', 'bidder2']).delete()
        Artwork.objects().delete()
        Notification.objects().delete()
        
        # Create seller
        self.seller = User(username='seller', email='seller@example.com', age=25)
        self.seller.set_password('testpass123')
        self.seller.save()
        self.seller.initialize_profile()
        
        # Create bidders
        self.bidder1 = User(username='bidder1', email='bidder1@example.com', age=25)
        self.bidder1.set_password('testpass123')
        self.bidder1.save()
        self.bidder1.initialize_profile()
        
        self.bidder2 = User(username='bidder2', email='bidder2@example.com', age=25)
        self.bidder2.set_password('testpass123')
        self.bidder2.save()
        self.bidder2.initialize_profile()
        
        # Create and publish artwork
        img = ArtworkImage(
            original_url='/media/test.jpg',
            thumbnail_url='/media/thumb_test.jpg',
            filename='test.jpg',
            size=1024
        )
        self.artwork = Artwork(
            title='Test Artwork',
            description='Test',
            images=[img],
            creator=self.seller,
            owner=self.seller,
            is_published=True,
            current_bid=100.0,
            status='available'
        )
        self.artwork.save()
        
        # Login as bidder1
        login_response = self.client.post('/api/users/login/', {
            'username': 'bidder1',
            'password': 'testpass123'
        })
        self.token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')

    def tearDown(self):
        User.objects(username__in=['seller', 'bidder1', 'bidder2']).delete()
        Artwork.objects().delete()
        Notification.objects().delete()

    def test_place_bid_success(self):
        """Test successful bid placement"""
        data = {'amount': 150.0}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/bid/', data, format='json')
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['message'], 'Bid placed successfully')
        self.assertEqual(response.data['artwork']['current_bid'], 150.0)
        
        # Verify bid history
        artwork = Artwork.objects(id=self.artwork.id).first()
        self.assertEqual(len(artwork.bid_history), 1)
        self.assertEqual(artwork.bid_history[0].amount, 150.0)
        self.assertEqual(str(artwork.bid_history[0].bidder.id), str(self.bidder1.id))

    def test_bid_must_be_higher_than_current(self):
        """Test that bid must be greater than current bid"""
        # Try to bid equal to current bid
        data = {'amount': 100.0}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/bid/', data, format='json')
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('must be greater than current bid', response.data['error'])
        
        # Try to bid less than current bid
        data = {'amount': 50.0}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/bid/', data, format='json')
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('must be greater than current bid', response.data['error'])

    def test_cannot_bid_on_own_artwork(self):
        """Test that owner cannot bid on their own artwork"""
        # Login as seller
        login_response = self.client.post('/api/users/login/', {
            'username': 'seller',
            'password': 'testpass123'
        })
        seller_token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {seller_token}')
        
        data = {'amount': 150.0}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/bid/', data, format='json')
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('cannot bid on your own artwork', response.data['error'])

    def test_cannot_bid_on_unpublished_artwork(self):
        """Test that cannot bid on unpublished artwork"""
        # Create unpublished artwork
        img = ArtworkImage(
            original_url='/media/test2.jpg',
            thumbnail_url='/media/thumb_test2.jpg',
            filename='test2.jpg',
            size=1024
        )
        unpublished = Artwork(
            title='Unpublished',
            description='Test',
            images=[img],
            creator=self.seller,
            owner=self.seller,
            is_published=False
        )
        unpublished.save()
        
        data = {'amount': 150.0}
        response = self.client.post(f'/api/artworks/{unpublished.id}/bid/', data, format='json')
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('not published', response.data['error'])

    def test_cannot_bid_on_sold_artwork(self):
        """Test that cannot bid on sold artwork"""
        self.artwork.status = 'sold'
        self.artwork.save()
        
        data = {'amount': 150.0}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/bid/', data, format='json')
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('no longer available', response.data['error'])

    def test_bid_history_preserved(self):
        """Test that bid history is preserved with multiple bids"""
        # First bid
        data = {'amount': 150.0}
        self.client.post(f'/api/artworks/{self.artwork.id}/bid/', data, format='json')
        
        # Login as bidder2
        login_response = self.client.post('/api/users/login/', {
            'username': 'bidder2',
            'password': 'testpass123'
        })
        bidder2_token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {bidder2_token}')
        
        # Second bid
        data = {'amount': 200.0}
        self.client.post(f'/api/artworks/{self.artwork.id}/bid/', data, format='json')
        
        # Login as bidder1 again
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
        
        # Third bid
        data = {'amount': 250.0}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/bid/', data, format='json')
        
        self.assertEqual(response.status_code, 200)
        
        # Verify all bids in history
        artwork = Artwork.objects(id=self.artwork.id).first()
        self.assertEqual(len(artwork.bid_history), 3)
        self.assertEqual(artwork.bid_history[0].amount, 150.0)
        self.assertEqual(artwork.bid_history[1].amount, 200.0)
        self.assertEqual(artwork.bid_history[2].amount, 250.0)
        self.assertEqual(artwork.current_bid, 250.0)

    def test_notification_created_for_owner(self):
        """Test that notification is created for artwork owner"""
        data = {'amount': 150.0}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/bid/', data, format='json')
        
        self.assertEqual(response.status_code, 200)
        
        # Check notification was created
        notifications = Notification.objects(user=self.seller)
        self.assertEqual(notifications.count(), 1)
        
        notification = notifications.first()
        self.assertEqual(notification.notification_type, 'bid')
        self.assertIn('bidder1', notification.message)
        self.assertIn('$150.00', notification.message)
        self.assertIn('Test Artwork', notification.message)
        self.assertFalse(notification.is_read)

    def test_highest_bid_reflects_latest(self):
        """Test that current_bid always reflects the highest bid"""
        # Place multiple bids
        data = {'amount': 150.0}
        self.client.post(f'/api/artworks/{self.artwork.id}/bid/', data, format='json')
        
        # Login as bidder2
        login_response = self.client.post('/api/users/login/', {
            'username': 'bidder2',
            'password': 'testpass123'
        })
        bidder2_token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {bidder2_token}')
        
        data = {'amount': 300.0}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/bid/', data, format='json')
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['artwork']['current_bid'], 300.0)
        
        # Verify in database
        artwork = Artwork.objects(id=self.artwork.id).first()
        self.assertEqual(artwork.current_bid, 300.0)

    def test_bid_amount_required(self):
        """Test that amount is required"""
        response = self.client.post(f'/api/artworks/{self.artwork.id}/bid/', {}, format='json')
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('amount is required', response.data['error'])

    def test_bid_amount_must_be_number(self):
        """Test that amount must be a valid number"""
        data = {'amount': 'invalid'}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/bid/', data, format='json')
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('must be a valid number', response.data['error'])

    def test_owner_can_view_bidder_details(self):
        """Test that owner can view bidder details in bid history"""
        # Place bid
        data = {'amount': 150.0}
        self.client.post(f'/api/artworks/{self.artwork.id}/bid/', data, format='json')
        
        # Login as seller
        login_response = self.client.post('/api/users/login/', {
            'username': 'seller',
            'password': 'testpass123'
        })
        seller_token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {seller_token}')
        
        # Get artwork details
        response = self.client.get(f'/api/artworks/{self.artwork.id}/')
        
        self.assertEqual(response.status_code, 200)
        self.assertGreater(len(response.data['bid_history']), 0)
        
        # Verify bidder details are present
        bid = response.data['bid_history'][0]
        self.assertIsNotNone(bid['bidder'])
        self.assertEqual(bid['amount'], 150.0)
        self.assertIsNotNone(bid['timestamp'])
