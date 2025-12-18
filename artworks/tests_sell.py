from django.test import TestCase
from rest_framework.test import APIClient
from users.models import User
from artworks.models import Artwork, ArtworkImage, Bid
from marketplace.models import Sale
from users.models_notification import Notification
import uuid


class SellArtworkTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        
        # Clean up
        User.objects(username__in=['seller', 'bidder1', 'bidder2']).delete()
        Artwork.objects().delete()
        Sale.objects().delete()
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
        
        # Add some bids
        self.bid1_id = str(uuid.uuid4())
        self.bid2_id = str(uuid.uuid4())
        
        bid1 = Bid(
            bid_id=self.bid1_id,
            bidder=self.bidder1,
            amount=150.0
        )
        bid2 = Bid(
            bid_id=self.bid2_id,
            bidder=self.bidder2,
            amount=200.0
        )
        self.artwork.bid_history = [bid1, bid2]
        self.artwork.save()
        
        # Login as seller
        login_response = self.client.post('/api/users/login/', {
            'username': 'seller',
            'password': 'testpass123'
        })
        self.token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')

    def tearDown(self):
        User.objects(username__in=['seller', 'bidder1', 'bidder2']).delete()
        Artwork.objects().delete()
        Sale.objects().delete()
        Notification.objects().delete()

    def test_sell_artwork_success(self):
        """Test successful artwork sale"""
        data = {'bid_id': self.bid2_id}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/sell/', data, format='json')
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['message'], 'Artwork sold successfully')
        
        # Verify artwork status
        artwork = Artwork.objects(id=self.artwork.id).first()
        self.assertEqual(artwork.status, 'sold')
        self.assertFalse(artwork.is_published)
        self.assertEqual(str(artwork.owner.id), str(self.bidder2.id))
        
        # Verify ownership history
        self.assertEqual(len(artwork.ownership_history), 1)
        self.assertEqual(str(artwork.ownership_history[0].owner.id), str(self.bidder2.id))
        self.assertEqual(str(artwork.ownership_history[0].acquired_from.id), str(self.seller.id))
        self.assertEqual(artwork.ownership_history[0].sale_amount, 200.0)

    def test_only_owner_can_sell(self):
        """Test that only the owner can sell the artwork"""
        # Login as bidder1
        login_response = self.client.post('/api/users/login/', {
            'username': 'bidder1',
            'password': 'testpass123'
        })
        bidder_token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {bidder_token}')
        
        data = {'bid_id': self.bid2_id}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/sell/', data, format='json')
        
        self.assertEqual(response.status_code, 404)
        self.assertIn('permission', response.data['error'].lower())

    def test_cannot_sell_without_bid_id(self):
        """Test that bid_id is required"""
        response = self.client.post(f'/api/artworks/{self.artwork.id}/sell/', {}, format='json')
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('bid_id is required', response.data['error'])

    def test_cannot_accept_nonexistent_bid(self):
        """Test that only existing bids can be accepted"""
        fake_bid_id = str(uuid.uuid4())
        data = {'bid_id': fake_bid_id}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/sell/', data, format='json')
        
        self.assertEqual(response.status_code, 404)
        self.assertIn('Bid not found', response.data['error'])

    def test_cannot_sell_unpublished_artwork(self):
        """Test that unpublished artwork cannot be sold"""
        self.artwork.is_published = False
        self.artwork.save()
        
        data = {'bid_id': self.bid2_id}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/sell/', data, format='json')
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('not published', response.data['error'])

    def test_cannot_sell_already_sold_artwork(self):
        """Test that already sold artwork cannot be sold again"""
        self.artwork.status = 'sold'
        self.artwork.save()
        
        data = {'bid_id': self.bid2_id}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/sell/', data, format='json')
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('already sold', response.data['error'])

    def test_sale_record_created(self):
        """Test that Sale record is created"""
        data = {'bid_id': self.bid2_id}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/sell/', data, format='json')
        
        self.assertEqual(response.status_code, 200)
        
        # Verify Sale record
        sales = Sale.objects(artwork=self.artwork)
        self.assertEqual(sales.count(), 1)
        
        sale = sales.first()
        self.assertEqual(str(sale.seller.id), str(self.seller.id))
        self.assertEqual(str(sale.buyer.id), str(self.bidder2.id))
        self.assertEqual(sale.amount, 200.0)
        self.assertEqual(sale.bid_id, self.bid2_id)

    def test_notifications_created_for_buyer_and_seller(self):
        """Test that notifications are created for both parties"""
        data = {'bid_id': self.bid2_id}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/sell/', data, format='json')
        
        self.assertEqual(response.status_code, 200)
        
        # Check buyer notification (payment notification)
        buyer_notifications = Notification.objects(user=self.bidder2, notification_type='payment')
        self.assertEqual(buyer_notifications.count(), 1)
        buyer_notif = buyer_notifications.first()
        self.assertIn('Won', buyer_notif.title)
        # Verify payment info is included
        self.assertIsNotNone(buyer_notif.payment_info)
        self.assertIn('payment_id', buyer_notif.payment_info)
        self.assertIn('order_id', buyer_notif.payment_info)
        self.assertIn('amount', buyer_notif.payment_info)
        self.assertEqual(buyer_notif.payment_info['amount'], 200.0)
        self.assertEqual(buyer_notif.payment_info['status'], 'created')
        
        # Check seller notification
        seller_notifications = Notification.objects(user=self.seller, notification_type='sale')
        self.assertEqual(seller_notifications.count(), 1)
        self.assertIn('Sold', seller_notifications.first().title)

    def test_artwork_removed_from_marketplace(self):
        """Test that sold artwork is removed from marketplace"""
        data = {'bid_id': self.bid2_id}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/sell/', data, format='json')
        
        self.assertEqual(response.status_code, 200)
        
        # Try to get published artworks
        response = self.client.get('/api/artworks/')
        artworks = response.data
        
        # Artwork should not be in the list
        artwork_ids = [a['id'] for a in artworks]
        self.assertNotIn(str(self.artwork.id), artwork_ids)

    def test_new_owner_sees_artwork_in_gallery(self):
        """Test that new owner can see artwork in their gallery"""
        data = {'bid_id': self.bid2_id}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/sell/', data, format='json')
        
        self.assertEqual(response.status_code, 200)
        
        # Login as new owner (bidder2)
        login_response = self.client.post('/api/users/login/', {
            'username': 'bidder2',
            'password': 'testpass123'
        })
        new_owner_token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {new_owner_token}')
        
        # Get owner's artworks
        response = self.client.get('/api/artworks/?owner=me')
        artworks = response.data
        
        # Artwork should be in new owner's gallery
        artwork_ids = [a['id'] for a in artworks]
        self.assertIn(str(self.artwork.id), artwork_ids)
        
        # Verify ownership
        artwork_data = next(a for a in artworks if a['id'] == str(self.artwork.id))
        self.assertEqual(artwork_data['owner_username'], 'bidder2')

    def test_reserve_price_validation(self):
        """Test that bid below reserve price cannot be accepted"""
        # Set reserve price higher than bid1
        self.artwork.reserve_price = 180.0
        self.artwork.save()
        
        data = {'bid_id': self.bid1_id}  # bid1 is 150.0
        response = self.client.post(f'/api/artworks/{self.artwork.id}/sell/', data, format='json')
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('below reserve price', response.data['error'])

    def test_ownership_history_audit_trail(self):
        """Test that ownership history maintains audit trail"""
        # First sale
        data = {'bid_id': self.bid2_id}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/sell/', data, format='json')
        self.assertEqual(response.status_code, 200)
        
        # Verify ownership history
        artwork = Artwork.objects(id=self.artwork.id).first()
        self.assertEqual(len(artwork.ownership_history), 1)
        
        # Check history details
        history = artwork.ownership_history[0]
        self.assertEqual(str(history.owner.id), str(self.bidder2.id))
        self.assertEqual(str(history.acquired_from.id), str(self.seller.id))
        self.assertEqual(history.sale_amount, 200.0)
        self.assertIsNotNone(history.acquired_at)

    def test_metadata_ownership_transferred(self):
        """Test that metadata ownership is transferred"""
        data = {'bid_id': self.bid2_id}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/sell/', data, format='json')
        
        self.assertEqual(response.status_code, 200)
        
        # Verify ownership transfer
        artwork = Artwork.objects(id=self.artwork.id).first()
        self.assertEqual(str(artwork.owner.id), str(self.bidder2.id))
        
        # Creator should remain the same
        self.assertEqual(str(artwork.creator.id), str(self.seller.id))

    def test_payment_simulation_flow(self):
        """Test complete payment simulation flow"""
        # Step 1: Accept bid and create payment order
        data = {'bid_id': self.bid2_id}
        response = self.client.post(f'/api/artworks/{self.artwork.id}/sell/', data, format='json')
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('payment_order', response.data)
        
        payment_order = response.data['payment_order']
        self.assertEqual(payment_order['amount'], 200.0)
        self.assertEqual(payment_order['currency'], 'USD')
        self.assertEqual(payment_order['status'], 'created')
        self.assertIn('payment_id', payment_order)
        self.assertIn('order_id', payment_order)
        
        # Step 2: Verify buyer received payment notification
        buyer_notifications = Notification.objects(user=self.bidder2, notification_type='payment')
        self.assertEqual(buyer_notifications.count(), 1)
        
        notification = buyer_notifications.first()
        self.assertIsNotNone(notification.payment_info)
        self.assertEqual(notification.payment_info['payment_id'], payment_order['payment_id'])
        self.assertEqual(notification.payment_info['status'], 'created')
        
        # Step 3: Process payment as buyer
        login_response = self.client.post('/api/users/login/', {
            'username': 'bidder2',
            'password': 'testpass123'
        })
        buyer_token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {buyer_token}')
        
        payment_response = self.client.post(
            f'/api/artworks/payments/{payment_order["payment_id"]}/process/',
            {'payment_method': 'razorpay', 'order_id': payment_order['order_id']},
            format='json'
        )
        
        self.assertEqual(payment_response.status_code, 200)
        self.assertEqual(payment_response.data['message'], 'Payment processed successfully')
        self.assertEqual(payment_response.data['payment']['status'], 'success')
        
        # Step 4: Verify notification was updated with payment status
        updated_notification = Notification.objects(id=notification.id).first()
        self.assertEqual(updated_notification.payment_info['status'], 'success')
        self.assertIn('transaction_id', updated_notification.payment_info)
        self.assertIn('processed_at', updated_notification.payment_info)
