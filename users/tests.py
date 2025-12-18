from django.test import TestCase
from rest_framework.test import APIClient
from .models import User
from django.core.files.uploadedfile import SimpleUploadedFile
import io
from PIL import Image


class UserRegistrationTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_user_registration_success(self):
        """Test successful user registration with profile initialization"""
        data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpass123',
            'age': 25
        }
        response = self.client.post('/api/users/register/', data)
        self.assertEqual(response.status_code, 201)
        self.assertIn('tokens', response.data)
        
        # Verify profile was created
        user = User.objects(username='testuser').first()
        self.assertIsNotNone(user)
        self.assertEqual(user.display_name, 'testuser')
        self.assertEqual(user.socials, {})
        self.assertIsNotNone(user.created_at)

    def test_user_registration_age_validation(self):
        """Test age validation - must be 18 or older"""
        data = {
            'username': 'younguser',
            'email': 'young@example.com',
            'password': 'testpass123',
            'age': 16
        }
        response = self.client.post('/api/users/register/', data)
        self.assertEqual(response.status_code, 400)

    def test_username_validation_no_spaces(self):
        """Test username cannot contain spaces"""
        data = {
            'username': 'test user',
            'email': 'test@example.com',
            'password': 'testpass123',
            'age': 25
        }
        response = self.client.post('/api/users/register/', data)
        self.assertEqual(response.status_code, 400)
        self.assertIn('username', response.data)

    def test_username_validation_no_special_chars(self):
        """Test username cannot contain special characters"""
        data = {
            'username': 'test@user!',
            'email': 'test@example.com',
            'password': 'testpass123',
            'age': 25
        }
        response = self.client.post('/api/users/register/', data)
        self.assertEqual(response.status_code, 400)
        self.assertIn('username', response.data)

    def test_username_validation_allows_underscore(self):
        """Test username can contain underscores"""
        data = {
            'username': 'test_user_123',
            'email': 'test@example.com',
            'password': 'testpass123',
            'age': 25
        }
        response = self.client.post('/api/users/register/', data)
        self.assertEqual(response.status_code, 201)
        
        # Clean up
        User.objects(username='test_user_123').delete()


class UserLoginTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        # Clean up any existing test users
        User.objects(username='testuser').delete()
        
        user = User(username='testuser', email='test@example.com', age=25)
        user.set_password('testpass123')
        user.save()
        user.initialize_profile()

    def tearDown(self):
        # Clean up after tests
        User.objects(username='testuser').delete()

    def test_user_login_success(self):
        """Test successful login"""
        data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        response = self.client.post('/api/users/login/', data)
        self.assertEqual(response.status_code, 200)
        self.assertIn('tokens', response.data)

    def test_user_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        data = {
            'username': 'testuser',
            'password': 'wrongpassword'
        }
        response = self.client.post('/api/users/login/', data)
        self.assertEqual(response.status_code, 401)


class UserProfileTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        # Clean up any existing test users
        User.objects(username='profileuser').delete()
        User.objects(username='otheruser').delete()
        
        self.user = User(username='profileuser', email='profile@example.com', age=25)
        self.user.set_password('testpass123')
        self.user.save()
        self.user.initialize_profile()
        
        # Login and get token
        login_response = self.client.post('/api/users/login/', {
            'username': 'profileuser',
            'password': 'testpass123'
        })
        self.token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')

    def tearDown(self):
        # Clean up after tests
        User.objects(username='profileuser').delete()
        User.objects(username='otheruser').delete()

    def test_get_profile(self):
        """Test GET /profile/ returns profile with correct fields"""
        response = self.client.get('/api/users/profile/')
        self.assertEqual(response.status_code, 200)
        
        # Verify all required fields are present
        self.assertIn('user_id', response.data)
        self.assertIn('username', response.data)
        self.assertIn('email', response.data)
        self.assertIn('display_name', response.data)
        self.assertIn('bio', response.data)
        self.assertIn('socials', response.data)
        self.assertIn('age', response.data)
        self.assertIn('profile_photo', response.data)
        self.assertIn('created_at', response.data)
        self.assertIn('updated_at', response.data)
        
        # Verify default values
        self.assertEqual(response.data['username'], 'profileuser')
        self.assertEqual(response.data['display_name'], 'profileuser')
        self.assertEqual(response.data['socials'], {})

    def test_update_profile(self):
        """Test PUT /profile/edit/ updates profile fields"""
        data = {
            'display_name': 'Updated Name',
            'first_name': 'John',
            'last_name': 'Doe',
            'bio': 'Updated bio',
            'age': 26,
            'socials': {
                'twitter': 'https://twitter.com/johndoe',
                'instagram': 'https://instagram.com/johndoe'
            }
        }
        response = self.client.put('/api/users/profile/edit/', data, format='json')
        self.assertEqual(response.status_code, 200)
        
        # Verify updates
        self.assertEqual(response.data['display_name'], 'Updated Name')
        self.assertEqual(response.data['first_name'], 'John')
        self.assertEqual(response.data['last_name'], 'Doe')
        self.assertEqual(response.data['bio'], 'Updated bio')
        self.assertEqual(response.data['age'], 26)
        self.assertEqual(response.data['socials']['twitter'], 'https://twitter.com/johndoe')

    def test_age_cannot_decrease(self):
        """Test that age cannot be decreased"""
        # First update age to 30
        self.client.put('/api/users/profile/edit/', {'age': 30}, format='json')
        
        # Try to decrease age to 25
        response = self.client.put('/api/users/profile/edit/', {'age': 25}, format='json')
        
        # Age should remain 30
        user = User.objects(username='profileuser').first()
        self.assertEqual(user.age, 30)

    def test_age_cannot_be_below_18(self):
        """Test that age cannot be set below 18"""
        response = self.client.put('/api/users/profile/edit/', {'age': 17}, format='json')
        self.assertEqual(response.status_code, 400)

    def test_profile_privacy(self):
        """Test that profile edit is only accessible to owner"""
        # Create another user
        other_user = User(username='otheruser', email='other@example.com', age=25)
        other_user.set_password('testpass123')
        other_user.save()
        
        # Try to access first user's profile with no auth
        self.client.credentials()  # Remove auth
        response = self.client.put('/api/users/profile/edit/', {'bio': 'Hacked'}, format='json')
        self.assertEqual(response.status_code, 401)


class ProfilePhotoUploadTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        # Clean up any existing test users
        User.objects(username='photouser').delete()
        
        self.user = User(username='photouser', email='photo@example.com', age=25)
        self.user.set_password('testpass123')
        self.user.save()
        self.user.initialize_profile()
        
        # Login and get token
        login_response = self.client.post('/api/users/login/', {
            'username': 'photouser',
            'password': 'testpass123'
        })
        self.token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')

    def tearDown(self):
        # Clean up after tests
        User.objects(username='photouser').delete()

    def create_test_image(self):
        """Create a test image file"""
        file = io.BytesIO()
        image = Image.new('RGB', (100, 100), color='red')
        image.save(file, 'JPEG')
        file.seek(0)
        return SimpleUploadedFile('test.jpg', file.read(), content_type='image/jpeg')

    def test_upload_profile_photo_success(self):
        """Test successful profile photo upload"""
        image = self.create_test_image()
        response = self.client.post('/api/users/profile/photo/', {
            'profile_photo': image
        }, format='multipart')
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('profile_photo', response.data)
        self.assertIn('/media/profile_photos/', response.data['profile_photo'])
        
        # Verify user profile_photo was updated
        user = User.objects(username='photouser').first()
        self.assertIsNotNone(user.profile_photo)
        self.assertIn('/media/profile_photos/', user.profile_photo)

    def test_upload_invalid_file_type(self):
        """Test upload with invalid file type"""
        file = SimpleUploadedFile('test.txt', b'not an image', content_type='text/plain')
        response = self.client.post('/api/users/profile/photo/', {
            'profile_photo': file
        }, format='multipart')
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.data)

    def test_upload_file_too_large(self):
        """Test upload with file larger than 5MB"""
        # Create a large file (6MB)
        large_file = io.BytesIO(b'0' * (6 * 1024 * 1024))
        file = SimpleUploadedFile('large.jpg', large_file.read(), content_type='image/jpeg')
        
        response = self.client.post('/api/users/profile/photo/', {
            'profile_photo': file
        }, format='multipart')
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.data)

    def test_upload_without_authentication(self):
        """Test upload without authentication"""
        self.client.credentials()  # Remove auth
        image = self.create_test_image()
        
        response = self.client.post('/api/users/profile/photo/', {
            'profile_photo': image
        }, format='multipart')
        
        self.assertEqual(response.status_code, 401)
