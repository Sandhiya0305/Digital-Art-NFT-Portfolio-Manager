from django.test import TestCase
from rest_framework.test import APIClient
from users.models import User
from artworks.models import Artwork, ArtworkImage
from marketplace.models import Sale


class CompleteMarketplaceFlowTestCase(TestCase):
    """Test the complete marketplace flow: publish -> bid -> sell"""
    
    def setUp(self):
        self.client = APIClient()
        
        # Clean up
        User.objects(username__in=['artist', 'collector1', 'collector2']).delete()
        Artwork.objects().delete()
        Sale.objects().delete()
        
        # Create users
        self.artist = User(username='artist', email='artist@example.com', age=30)
        self.artist.set_password('testpass123')
        self.artist.save()
        self.artist.initialize_profile()
        
        self.collector1 = User(username='collector1', email='collector1@example.com', age=28)
        self.collector1.set_password('testpass123')
        self.collector1.save()
        self.collector1.initialize_profile()
        
        self.collector2 = User(username='collector2', email='collector2@example.com', age=35)
        self.collector2.set_password('testpass123')
        self.collector2.save()
        self.collector2.initialize_profile()

    def tearDown(self):
        User.objects(username__in=['artist', 'collector1', 'collector2']).delete()
        Artwork.objects().delete()
        Sale.objects().delete()

    def test_complete_marketplace_flow(self):
        """Test complete flow: create -> publish -> bid -> sell -> verify"""
        
        # Step 1: Artist creates artwork
        login_response = self.client.post('/api/users/login/', {
            'username': 'artist',
            'password': 'testpass123'
        })
        artist_token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {artist_token}')
        
        # Create artwork (simplified - in real scenario would upload images)
        img = ArtworkImage(
            original_url='/media/test.jpg',
            thumbnail_url='/media/thumb_test.jpg',
            filename='test.jpg',
            size=1024
        )
        artwork = Artwork(
            title='Digital Masterpiece',
            description='A beautiful digital artwork',
            images=[img],
            creator=self.artist,
            owner=self.artist
        )
        artwork.save()
        
        # Verify artwork is in artist's gallery
        response = self.client.get('/api/artworks/?owner=me')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Digital Masterpiece')
        
        # Step 2: Artist publishes to marketplace
        publish_data = {
            'starting_amount': 100.0,
            'reserve_price': 250.0,
            'auction_duration_days': 7
        }
        response = self.client.post(f'/api/artworks/{artwork.id}/publish/', publish_data, format='json')
        self.assertEqual(response.status_code, 200)
        
        # Verify artwork is published
        artwork.reload()
        self.assertTrue(artwork.is_published)
        self.assertEqual(artwork.current_bid, 100.0)
        self.assertEqual(artwork.status, 'available')
        
        # Verify artwork appears in marketplace
        response = self.client.get('/api/artworks/')
        published_artworks = response.data
        self.assertEqual(len(published_artworks), 1)
        
        # Step 3: Collector1 places first bid
        login_response = self.client.post('/api/users/login/', {
            'username': 'collector1',
            'password': 'testpass123'
        })
        collector1_token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {collector1_token}')
        
        bid1_data = {'amount': 150.0}
        response = self.client.post(f'/api/artworks/{artwork.id}/bid/', bid1_data, format='json')
        self.assertEqual(response.status_code, 200)
        bid1_id = response.data['bid']['bid_id']
        
        # Verify bid was recorded
        artwork.reload()
        self.assertEqual(artwork.current_bid, 150.0)
        self.assertEqual(len(artwork.bid_history), 1)
        
        # Step 4: Collector2 places higher bid
        login_response = self.client.post('/api/users/login/', {
            'username': 'collector2',
            'password': 'testpass123'
        })
        collector2_token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {collector2_token}')
        
        bid2_data = {'amount': 300.0}
        response = self.client.post(f'/api/artworks/{artwork.id}/bid/', bid2_data, format='json')
        self.assertEqual(response.status_code, 200)
        bid2_id = response.data['bid']['bid_id']
        
        # Verify second bid
        artwork.reload()
        self.assertEqual(artwork.current_bid, 300.0)
        self.assertEqual(len(artwork.bid_history), 2)
        
        # Step 5: Collector1 places even higher bid
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {collector1_token}')
        
        bid3_data = {'amount': 350.0}
        response = self.client.post(f'/api/artworks/{artwork.id}/bid/', bid3_data, format='json')
        self.assertEqual(response.status_code, 200)
        bid3_id = response.data['bid']['bid_id']
        
        # Verify third bid
        artwork.reload()
        self.assertEqual(artwork.current_bid, 350.0)
        self.assertEqual(len(artwork.bid_history), 3)
        
        # Step 6: Artist accepts collector1's highest bid
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {artist_token}')
        
        sell_data = {'bid_id': bid3_id}
        response = self.client.post(f'/api/artworks/{artwork.id}/sell/', sell_data, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['message'], 'Artwork sold successfully')
        
        # Verify sale details
        sale_info = response.data['sale']
        self.assertEqual(sale_info['seller'], 'artist')
        self.assertEqual(sale_info['buyer'], 'collector1')
        self.assertEqual(sale_info['amount'], 350.0)
        
        # Step 7: Verify artwork status after sale
        artwork.reload()
        self.assertEqual(artwork.status, 'sold')
        self.assertFalse(artwork.is_published)
        self.assertEqual(str(artwork.owner.id), str(self.collector1.id))
        self.assertEqual(str(artwork.creator.id), str(self.artist.id))
        
        # Verify ownership history
        self.assertEqual(len(artwork.ownership_history), 1)
        history = artwork.ownership_history[0]
        self.assertEqual(str(history.owner.id), str(self.collector1.id))
        self.assertEqual(str(history.acquired_from.id), str(self.artist.id))
        self.assertEqual(history.sale_amount, 350.0)
        
        # Step 8: Verify Sale record was created
        sales = Sale.objects(artwork=artwork)
        self.assertEqual(sales.count(), 1)
        sale = sales.first()
        self.assertEqual(str(sale.seller.id), str(self.artist.id))
        self.assertEqual(str(sale.buyer.id), str(self.collector1.id))
        self.assertEqual(sale.amount, 350.0)
        self.assertEqual(sale.bid_id, bid3_id)
        
        # Step 9: Verify artwork removed from marketplace
        response = self.client.get('/api/artworks/')
        published_artworks = response.data
        self.assertEqual(len(published_artworks), 0)
        
        # Step 10: Verify artist no longer sees it in their gallery
        response = self.client.get('/api/artworks/?owner=me')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)
        
        # Step 11: Verify new owner (collector1) sees it in their gallery
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {collector1_token}')
        response = self.client.get('/api/artworks/?owner=me')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Digital Masterpiece')
        self.assertEqual(response.data[0]['owner_username'], 'collector1')
        self.assertEqual(response.data[0]['creator_username'], 'artist')
        self.assertEqual(response.data[0]['status'], 'sold')
        
        # Step 12: Verify collector2 (losing bidder) doesn't see it
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {collector2_token}')
        response = self.client.get('/api/artworks/?owner=me')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)
        
        print("\n✅ Complete marketplace flow test passed!")
        print(f"   - Artwork created by {self.artist.username}")
        print(f"   - Published with starting bid $100")
        print(f"   - Received 3 bids: $150, $300, $350")
        print(f"   - Sold to {self.collector1.username} for $350")
        print(f"   - Ownership transferred successfully")
        print(f"   - Audit trail maintained")
