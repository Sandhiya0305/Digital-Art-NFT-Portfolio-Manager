from django.test import TestCase
from rest_framework.test import APIClient
from users.models import User
from .models import Artwork, ArtworkImage
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
import io


class ArtworkCreationTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        # Clean up
        User.objects(username='artworkuser').delete()
        
        self.user = User(username='artworkuser', email='artwork@example.com', age=25)
        self.user.set_password('testpass123')
        self.user.save()
        self.user.initialize_profile()
        
        # Login
        login_response = self.client.post('/api/users/login/', {
            'username': 'artworkuser',
            'password': 'testpass123'
        })
        self.token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')

    def tearDown(self):
        User.objects(username='artworkuser').delete()
        Artwork.objects(title='Test Artwork').delete()

    def create_test_image(self, name='test.jpg'):
        """Create a test image file"""
        file = io.BytesIO()
        image = Image.new('RGB', (100, 100), color='red')
        image.save(file, 'JPEG')
        file.seek(0)
        return SimpleUploadedFile(name, file.read(), content_type='image/jpeg')

    def test_create_artwork_success(self):
        """Test successful artwork creation with images"""
        image1 = self.create_test_image('image1.jpg')
        image2 = self.create_test_image('image2.jpg')
        
        data = {
            'title': 'Test Artwork',
            'description': 'Test description',
            'metadata': '{"category": "digital-art", "tags": ["test", "art"]}',
            'images': [image1, image2]
        }
        
        response = self.client.post('/api/artworks/', data, format='multipart')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['title'], 'Test Artwork')
        self.assertEqual(len(response.data['images']), 2)
        self.assertIsNotNone(response.data['artwork_id'])

    def test_create_artwork_without_images(self):
        """Test artwork creation fails without images"""
        data = {
            'title': 'Test Artwork',
            'description': 'Test description'
        }
        
        response = self.client.post('/api/artworks/', data, format='multipart')
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.data)

    def test_create_artwork_without_title(self):
        """Test artwork creation fails without title"""
        image = self.create_test_image()
        
        data = {
            'description': 'Test description',
            'images': [image]
        }
        
        response = self.client.post('/api/artworks/', data, format='multipart')
        self.assertEqual(response.status_code, 400)


class ArtworkListTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        # Clean up
        User.objects(username='artworkuser').delete()
        
        self.user = User(username='artworkuser', email='artwork@example.com', age=25)
        self.user.set_password('testpass123')
        self.user.save()
        self.user.initialize_profile()
        
        # Login
        login_response = self.client.post('/api/users/login/', {
            'username': 'artworkuser',
            'password': 'testpass123'
        })
        self.token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
        
        # Create test artwork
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
            creator=self.user,
            owner=self.user
        )
        self.artwork.save()

    def tearDown(self):
        User.objects(username='artworkuser').delete()
        Artwork.objects(title='Test Artwork').delete()

    def test_list_user_artworks(self):
        """Test listing user's own artworks"""
        response = self.client.get('/api/artworks/?owner=me')
        self.assertEqual(response.status_code, 200)
        self.assertGreater(len(response.data), 0)
        self.assertEqual(response.data[0]['title'], 'Test Artwork')

    def test_get_artwork_detail(self):
        """Test getting artwork details"""
        response = self.client.get(f'/api/artworks/{self.artwork.id}/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['title'], 'Test Artwork')
        self.assertEqual(response.data['views'], 1)  # Views incremented


class ArtworkUpdateTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        # Clean up
        User.objects(username='artworkuser').delete()
        
        self.user = User(username='artworkuser', email='artwork@example.com', age=25)
        self.user.set_password('testpass123')
        self.user.save()
        self.user.initialize_profile()
        
        # Login
        login_response = self.client.post('/api/users/login/', {
            'username': 'artworkuser',
            'password': 'testpass123'
        })
        self.token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
        
        # Create test artwork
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
            creator=self.user,
            owner=self.user
        )
        self.artwork.save()

    def tearDown(self):
        User.objects(username='artworkuser').delete()
        Artwork.objects().delete()

    def test_update_artwork(self):
        """Test updating artwork"""
        data = {
            'title': 'Updated Title',
            'description': 'Updated description',
            'is_published': True
        }
        
        response = self.client.put(
            f'/api/artworks/{self.artwork.id}/',
            data,
            format='json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['title'], 'Updated Title')
        self.assertTrue(response.data['is_published'])
        self.assertIsNotNone(response.data['published_at'])

    def test_update_artwork_unauthorized(self):
        """Test that only owner can update artwork"""
        # Create another user
        other_user = User(username='otheruser', email='other@example.com', age=25)
        other_user.set_password('testpass123')
        other_user.save()
        
        # Login as other user
        login_response = self.client.post('/api/users/login/', {
            'username': 'otheruser',
            'password': 'testpass123'
        })
        other_token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {other_token}')
        
        data = {'title': 'Hacked Title'}
        response = self.client.put(
            f'/api/artworks/{self.artwork.id}/',
            data,
            format='json'
        )
        self.assertEqual(response.status_code, 404)
        
        # Cleanup
        User.objects(username='otheruser').delete()

    def test_delete_artwork(self):
        """Test deleting artwork"""
        artwork_id = str(self.artwork.id)
        
        response = self.client.delete(f'/api/artworks/{artwork_id}/')
        self.assertEqual(response.status_code, 204)
        
        # Verify artwork is deleted
        artwork = Artwork.objects(id=artwork_id).first()
        self.assertIsNone(artwork)


class ArtworkPublishTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        # Clean up
        User.objects(username='artworkuser').delete()
        
        self.user = User(username='artworkuser', email='artwork@example.com', age=25)
        self.user.set_password('testpass123')
        self.user.save()
        self.user.initialize_profile()
        
        # Login
        login_response = self.client.post('/api/users/login/', {
            'username': 'artworkuser',
            'password': 'testpass123'
        })
        self.token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')

    def tearDown(self):
        User.objects(username='artworkuser').delete()
        Artwork.objects().delete()

    def test_publish_artwork(self):
        """Test publishing artwork sets published_at timestamp"""
        # Create artwork
        img = ArtworkImage(
            original_url='/media/test.jpg',
            thumbnail_url='/media/thumb_test.jpg',
            filename='test.jpg',
            size=1024
        )
        artwork = Artwork(
            title='Test Artwork',
            description='Test',
            images=[img],
            creator=self.user,
            owner=self.user,
            is_published=False
        )
        artwork.save()
        
        # Publish it
        response = self.client.put(
            f'/api/artworks/{artwork.id}/',
            {'is_published': True},
            format='json'
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['is_published'])
        self.assertIsNotNone(response.data['published_at'])

    def test_list_published_artworks(self):
        """Test listing only published artworks"""
        # Create published artwork
        img = ArtworkImage(
            original_url='/media/test.jpg',
            thumbnail_url='/media/thumb_test.jpg',
            filename='test.jpg',
            size=1024
        )
        published_artwork = Artwork(
            title='Published Artwork',
            description='Test',
            images=[img],
            creator=self.user,
            owner=self.user,
            is_published=True
        )
        published_artwork.save()
        
        # Create unpublished artwork
        unpublished_artwork = Artwork(
            title='Unpublished Artwork',
            description='Test',
            images=[img],
            creator=self.user,
            owner=self.user,
            is_published=False
        )
        unpublished_artwork.save()
        
        # List published artworks
        response = self.client.get('/api/artworks/public/list/')
        self.assertEqual(response.status_code, 200)
        
        # Should only contain published artwork
        titles = [art['title'] for art in response.data]
        self.assertIn('Published Artwork', titles)
        self.assertNotIn('Unpublished Artwork', titles)
