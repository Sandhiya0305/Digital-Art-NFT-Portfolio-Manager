# NFT Portfolio Manager 🎨

A comprehensive Django-based NFT portfolio management and marketplace platform with bidding, payment simulation, and real-time notifications.

## 📋 Table of Contents

- [Overview](#overview)
- [Tech Stack](#tech-stack)
- [Features](#features)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [API Endpoints](#api-endpoints)
- [Database Schema](#database-schema)
- [Application Flow](#application-flow)
- [Testing](#testing)
- [Deployment](#deployment)
- [Documentation](#documentation)
- [Troubleshooting](#troubleshooting)

---

## Overview

NFT Portfolio Manager is a full-stack web application that enables users to:

- **Create and manage** digital artwork portfolios
- **Publish artworks** to an NFT marketplace
- **Place and accept bids** on artworks
- **Transfer ownership** of artworks
- **Process payments** with simulated payment gateway
- **Receive notifications** about bids, sales, and payments
- **Track analytics** and manage portfolios

The application is built with Django, MongoDB, and modern web technologies, providing a seamless experience for NFT creators and collectors.

---

## Tech Stack

### Backend
- **Framework**: Django 4.2.7
- **API**: Django REST Framework 3.14.0
- **Authentication**: JWT (djangorestframework-simplejwt 5.3.0)
- **Database**: MongoDB (via MongoEngine 0.27.0)
- **Python**: 3.11+

### Frontend
- **Templates**: Django Templates (Jinja2)
- **Styling**: CSS3 with responsive design
- **JavaScript**: Vanilla JS for interactivity
- **Theme**: Deep indigo/teal professional design

### Additional Libraries
- **Image Processing**: Pillow 10.1.0
- **Environment Management**: python-dotenv 1.0.0
- **CORS**: django-cors-headers 4.3.0
- **Payment Gateway**: razorpay 1.4.2 (for integration)
- **Testing**: pytest 7.4.3, pytest-django 4.7.0

### DevOps
- **Containerization**: Docker & Docker Compose
- **Database**: MongoDB (local or Atlas)
- **Web Server**: Django development server (Gunicorn for production)

---

## Features

### ✅ User Management
- User registration with age validation (≥18)
- Secure JWT-based authentication
- Profile management with avatar upload
- User profile viewing and editing
- Password hashing and security

### ✅ Artwork Management
- Create, read, update, delete (CRUD) artworks
- Multiple image uploads per artwork
- Artwork metadata and descriptions
- View tracking for artworks
- Publish to marketplace functionality
- Ownership history tracking

### ✅ NFT Marketplace
- Browse published artworks
- Advanced bidding system
- Bid history tracking
- Current highest bid display
- Listing management
- Artwork status tracking (available/sold)

### ✅ Bidding System
- Place bids on artworks
- Automatic bid validation
- Bid history with timestamps
- Highest bidder tracking
- Accept bid functionality
- Automatic ownership transfer

### ✅ Payment Simulation
- Automatic payment order creation
- Unique payment and order IDs
- Payment status tracking
- Transaction ID generation
- Processed timestamp recording
- Ready for Razorpay integration

### ✅ Notifications System
- Real-time notifications
- Click-to-open message interface
- Auto-mark as read functionality
- Payment notifications with details
- Bid notifications
- Sale notifications
- System notifications

### ✅ Admin Panel
- Dashboard with analytics
- User statistics
- Artwork statistics
- Listing statistics
- Admin management interface

---

## Project Structure

```
nft-portfolio/
│
├── nft_portfolio/                 # Main Django project
│   ├── __init__.py
│   ├── settings.py               # Django settings with MongoDB config
│   ├── urls.py                   # Main URL routing
│   ├── wsgi.py                   # WSGI configuration
│   ├── asgi.py                   # ASGI configuration
│   ├── health.py                 # Health check endpoint
│   ├── views.py                  # Main views
│   ├── admin_config.py           # Admin configuration
│   └── mongo_admin.py            # MongoDB admin setup
│
├── users/                         # User management app
│   ├── models.py                 # User model (MongoEngine)
│   ├── views.py                  # User registration, login, profile APIs
│   ├── views_notifications.py    # Notification views
│   ├── serializers.py            # DRF serializers
│   ├── authentication.py         # JWT authentication
│   ├── models_notification.py    # Notification model
│   ├── urls.py                   # User API routes
│   ├── urls_views.py             # User view routes
│   ├── admin.py                  # Admin configuration
│   ├── apps.py                   # App configuration
│   └── tests.py                  # User tests
│
├── artworks/                      # Artwork portfolio app
│   ├── models.py                 # Artwork, ArtworkImage, Bid models
│   ├── views.py                  # Artwork CRUD, publish, sell APIs
│   ├── payment_service.py        # Payment simulation service
│   ├── serializers.py            # Artwork serializers
│   ├── urls.py                   # Artwork API routes
│   ├── admin.py                  # Admin configuration
│   ├── apps.py                   # App configuration
│   ├── tests.py                  # Artwork tests
│   ├── tests_bidding.py          # Bidding tests
│   ├── tests_sell.py             # Sell/payment tests
│   └── tests_complete_flow.py    # Complete flow tests
│
├── marketplace/                   # NFT marketplace app
│   ├── models.py                 # Listing, Bid, Transaction, Sale models
│   ├── views.py                  # Marketplace APIs
│   ├── views_marketplace.py      # Marketplace view
│   ├── serializers.py            # Marketplace serializers
│   ├── urls.py                   # Marketplace API routes
│   ├── admin.py                  # Admin configuration
│   ├── apps.py                   # App configuration
│   └── tests.py                  # Marketplace tests
│
├── adminpanel/                    # Admin panel app
│   ├── views.py                  # Admin dashboard views
│   ├── urls.py                   # Admin routes
│   ├── models.py                 # Admin models
│   ├── admin.py                  # Admin configuration
│   ├── apps.py                   # App configuration
│   └── tests.py                  # Admin tests
│
├── analytics/                     # Analytics app
│   ├── views.py                  # Analytics APIs
│   ├── urls.py                   # Analytics routes
│   ├── models.py                 # Analytics models
│   ├── admin.py                  # Admin configuration
│   ├── apps.py                   # App configuration
│   └── tests.py                  # Analytics tests
│
├── templates/                     # HTML templates
│   ├── base.html                 # Base template
│   ├── home.html                 # Home page
│   ├── users/
│   │   ├── register.html         # Registration page
│   │   ├── login.html            # Login page
│   │   ├── profile.html          # Profile page
│   │   └── notifications.html    # Notifications page
│   ├── artworks/
│   │   ├── new.html              # Create artwork page
│   │   ├── gallery.html          # Artwork gallery
│   │   ├── detail.html           # Artwork detail page
│   │   ├── publish.html          # Publish to marketplace
│   │   └── bid.html              # Bid page
│   ├── marketplace/
│   │   └── marketplace.html      # Marketplace page
│   └── adminpanel/
│       └── dashboard.html        # Admin dashboard
│
├── static/                        # Static files
│   ├── css/
│   │   └── style.css             # Main stylesheet
│   └── js/
│       └── main.js               # Main JavaScript
│
├── media/                         # User-uploaded files
│   ├── artworks/                 # Artwork images
│   ├── avatars/                  # User avatars
│   └── profile_photos/           # Profile photos
│
├── tests/                         # Test files
│   ├── __init__.py
│   └── test_health.py            # Health check tests
│
├── manage.py                      # Django management script
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment variables template
├── .env                           # Environment variables (local)
├── .gitignore                     # Git ignore rules
└── README.md                      # This file
```

---

## Installation

### Prerequisites

- Python 3.11 or higher
- MongoDB (local or Atlas)
- pip (Python package manager)
- Git

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd nft-portfolio
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your configuration
# Important variables:
# - SECRET_KEY: Django secret key
# - DEBUG: Set to False in production
# - MONGO_URI: MongoDB connection string
# - ALLOWED_HOSTS: Allowed hostnames
```

### Step 5: Verify MongoDB Connection

```bash
# Test MongoDB connection
python manage.py shell
>>> from mongoengine import connect
>>> connect('nft', host='mongodb://localhost:27017')
# Should connect without errors
```

---

## Configuration

### Environment Variables (.env)

```env
# Django Configuration
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# MongoDB Configuration
MONGO_URI=mongodb://localhost:27017

# Razorpay Configuration (optional)
RAZORPAY_KEY_ID=your_razorpay_key_id
RAZORPAY_KEY_SECRET=your_razorpay_key_secret
```

### MongoDB Setup

**Local MongoDB:**
```bash
# Windows: MongoDB runs as a service automatically
# Linux: sudo systemctl start mongod
# Mac: brew services start mongodb-community
```

**MongoDB Atlas (Cloud):**
1. Create account at https://www.mongodb.com/cloud/atlas
2. Create a cluster
3. Get connection string
4. Update `MONGO_URI` in `.env`

---

## Running the Application

### Quick Start

```bash
# Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Run migrations
python manage.py migrate

# Start development server
python manage.py runserver
```

### Access Points

- **Application**: http://localhost:8000/
- **Health Check**: http://localhost:8000/health/
- **Admin Panel**: http://localhost:8000/admin/
- **API Root**: http://localhost:8000/api/

---

## API Endpoints

### Health & Status

```
GET /health/
Response: { "status": "OK", "message": "Service is healthy", "database": "connected" }
```

### User Management

```
POST   /api/users/register/          # Register new user
POST   /api/users/login/             # Login and get JWT token
GET    /api/users/profile/           # Get user profile
PUT    /api/users/profile/           # Update user profile
POST   /api/users/profile/photo/     # Upload profile photo
GET    /api/users/notifications/     # Get user notifications
POST   /api/users/notifications/<id>/read/  # Mark notification as read
```

### Artwork Management

```
GET    /api/artworks/                # List user's artworks
POST   /api/artworks/                # Create new artwork
GET    /api/artworks/<id>/           # Get artwork details
PUT    /api/artworks/<id>/           # Update artwork
DELETE /api/artworks/<id>/           # Delete artwork
GET    /api/artworks/public/list/    # List public artworks
POST   /api/artworks/<id>/publish/   # Publish to marketplace
POST   /api/artworks/<id>/bid/       # Place bid on artwork
POST   /api/artworks/<id>/sell/      # Accept bid and sell
```

### Marketplace

```
GET    /api/marketplace/listings/    # List all marketplace listings
POST   /api/marketplace/listings/<id>/bid/    # Place bid
POST   /api/marketplace/listings/<id>/accept/ # Accept bid
```

### Payments

```
GET    /api/artworks/payments/methods/       # Get payment methods
POST   /api/artworks/payments/<id>/process/  # Process payment
```

### Analytics

```
GET    /api/analytics/admin/         # Get admin analytics
```

---

## Database Schema

### MongoDB Collections

#### Users Collection
```javascript
{
  _id: ObjectId,
  username: String,
  email: String,
  password: String (hashed),
  age: Number,
  bio: String,
  avatar_url: String,
  created_at: DateTime,
  updated_at: DateTime
}
```

#### Artworks Collection
```javascript
{
  _id: ObjectId,
  title: String,
  description: String,
  images: [
    {
      original_url: String,
      thumbnail_url: String,
      filename: String,
      size: Number
    }
  ],
  creator: ObjectId (User),
  owner: ObjectId (User),
  is_published: Boolean,
  status: String (available/sold),
  current_bid: Number,
  reserve_price: Number,
  bid_history: [
    {
      bid_id: String,
      bidder: ObjectId (User),
      amount: Number,
      timestamp: DateTime
    }
  ],
  ownership_history: [
    {
      owner: ObjectId (User),
      acquired_at: DateTime,
      acquired_from: ObjectId (User),
      sale_amount: Number
    }
  ],
  view_count: Number,
  created_at: DateTime,
  published_at: DateTime,
  updated_at: DateTime
}
```

#### Listings Collection
```javascript
{
  _id: ObjectId,
  artwork: ObjectId (Artwork),
  seller: ObjectId (User),
  starting_bid: Number,
  current_bid: Number,
  highest_bidder: ObjectId (User),
  bids: [
    {
      bidder: ObjectId (User),
      amount: Number,
      timestamp: DateTime
    }
  ],
  is_active: Boolean,
  is_sold: Boolean,
  created_at: DateTime,
  updated_at: DateTime,
  sold_at: DateTime
}
```

#### Transactions Collection
```javascript
{
  _id: ObjectId,
  listing: ObjectId (Listing),
  artwork: ObjectId (Artwork),
  seller: ObjectId (User),
  buyer: ObjectId (User),
  amount: Number,
  transaction_date: DateTime
}
```

#### Sales Collection
```javascript
{
  _id: ObjectId,
  artwork: ObjectId (Artwork),
  seller: ObjectId (User),
  buyer: ObjectId (User),
  amount: Number,
  bid_id: String,
  timestamp: DateTime
}
```

#### Notifications Collection
```javascript
{
  _id: ObjectId,
  user: ObjectId (User),
  title: String,
  message: String,
  notification_type: String (bid/sale/system/payment),
  related_id: String,
  payment_info: {
    order_id: String,
    payment_id: String,
    amount: Number,
    currency: String,
    status: String,
    payment_method: String,
    created_at: DateTime,
    transaction_id: String,
    processed_at: DateTime
  },
  is_read: Boolean,
  created_at: DateTime
}
```

---

## Application Flow

### User Registration & Authentication Flow

```
1. User visits /register/
   ↓
2. Fills registration form (username, email, password, age)
   ↓
3. Age validation (must be ≥18)
   ↓
4. Password hashing and user creation
   ↓
5. Redirect to login page
   ↓
6. User logs in with credentials
   ↓
7. JWT token generated and stored
   ↓
8. Redirect to profile/dashboard
```

### Artwork Creation & Publishing Flow

```
1. User clicks "Create Artwork"
   ↓
2. Uploads images and fills metadata
   ↓
3. Artwork saved to database (unpublished)
   ↓
4. User views artwork in gallery
   ↓
5. User clicks "Publish to Marketplace"
   ↓
6. Sets starting bid price
   ↓
7. Artwork published and visible in marketplace
   ↓
8. Artwork status changes to "available"
```

### Bidding & Purchase Flow

```
1. User browses marketplace
   ↓
2. Clicks on artwork to view details
   ↓
3. Sees current bid and bid history
   ↓
4. Places bid (must be higher than current bid)
   ↓
5. Bid recorded in bid_history
   ↓
6. Current bid and highest_bidder updated
   ↓
7. Other bidders notified
   ↓
8. Owner reviews bids
   ↓
9. Owner clicks "Accept Bid"
   ↓
10. Ownership transferred to buyer
    ↓
11. Payment order created
    ↓
12. Buyer receives payment notification
```

### Payment Processing Flow

```
1. Buyer receives payment notification
   ↓
2. Notification shows payment details
   ↓
3. Buyer clicks "Process Payment"
   ↓
4. Payment simulated (or real Razorpay integration)
   ↓
5. Transaction ID generated
   ↓
6. Payment status updated to "success"
   ↓
7. Notification auto-marked as read
   ↓
8. Buyer sees success confirmation
```

### Notification Flow

```
1. Event occurs (bid placed, artwork sold, payment processed)
   ↓
2. Notification created in database
   ↓
3. Notification appears in user's notification list
   ↓
4. User sees notification with preview
   ↓
5. User clicks to open notification
   ↓
6. Modal opens with full message
   ↓
7. Notification auto-marked as read
   ↓
8. User can take action (process payment, etc.)
   ↓
9. User closes modal
```

---

## Testing

### Run All Tests

```bash
# Using pytest
pytest

# Using Django test runner
python manage.py test

# With verbose output
pytest -v

# Run specific test file
pytest tests/test_health.py -v

# Run specific test class
pytest artworks/tests_sell.py::SellArtworkTestCase -v

# Run specific test method
pytest artworks/tests_sell.py::SellArtworkTestCase::test_payment_simulation_flow -v
```

### Test Coverage

```bash
# Generate coverage report
coverage run --source='.' manage.py test
coverage report
coverage html  # Generate HTML report
```

### Test Files

- `tests/test_health.py` - Health check and database connection tests
- `users/tests.py` - User registration and authentication tests
- `artworks/tests.py` - Artwork CRUD tests
- `artworks/tests_bidding.py` - Bidding system tests
- `artworks/tests_sell.py` - Sell and payment tests (14 tests, all passing)
- `artworks/tests_complete_flow.py` - Complete flow tests
- `marketplace/tests.py` - Marketplace tests
- `adminpanel/tests.py` - Admin panel tests
- `analytics/tests.py` - Analytics tests

---

## Deployment

### Production Checklist

- [ ] Set `DEBUG = False` in `.env`
- [ ] Update `SECRET_KEY` with a secure value
- [ ] Configure `ALLOWED_HOSTS` with production domain
- [ ] Set up MongoDB Atlas for production database
- [ ] Configure Razorpay credentials for real payments
- [ ] Set up SSL/TLS certificates
- [ ] Configure static files serving (Whitenoise or CDN)
- [ ] Set up email backend for notifications
- [ ] Configure logging and monitoring
- [ ] Run security checks: `python manage.py check --deploy`

### Docker Deployment

```bash
# Build Docker image
docker build -t nft-portfolio .

# Run Docker container
docker run -p 8000:8000 --env-file .env nft-portfolio

# Or use Docker Compose
docker-compose -f docker-compose.yml up -d
```

### Production Server (Gunicorn)

```bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn
gunicorn nft_portfolio.wsgi:application --bind 0.0.0.0:8000 --workers 4
```

### Reverse Proxy (Nginx)

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /static/ {
        alias /path/to/staticfiles/;
    }

    location /media/ {
        alias /path/to/media/;
    }
}
```

---

## Documentation

- **README.md** - This file (project overview and setup guide)
- Inline API documentation in views.py files

---

## Troubleshooting

### Common Issues

#### MongoDB Connection Failed

**Problem**: `mongoengine.connection.ConnectionFailure`

**Solution**:
```bash
# Check MongoDB is running
# Windows: Check Services
# Linux: sudo systemctl status mongod
# Mac: brew services list

# Verify connection string in .env
# Test connection: python manage.py shell
```

#### Port 8000 Already in Use

**Problem**: `Address already in use`

**Solution**:
```bash
# Use different port
python manage.py runserver 8080

# Or kill process using port 8000
# Windows: netstat -ano | findstr :8000
# Linux/Mac: lsof -i :8000
```

#### Module Not Found

**Problem**: `ModuleNotFoundError`

**Solution**:
```bash
# Reinstall dependencies
pip install -r requirements.txt

# Verify virtual environment is activated
which python  # Should show venv path
```

#### Static Files Not Loading

**Problem**: CSS/JS files return 404

**Solution**:
```bash
# Collect static files
python manage.py collectstatic --noinput

# Check STATIC_ROOT and STATIC_URL in settings.py
```

#### JWT Token Invalid

**Problem**: `Invalid token` error

**Solution**:
```bash
# Token may have expired
# Get new token by logging in again
# Check token format: "Bearer <token>"
```

#### Image Upload Fails

**Problem**: Images not saving

**Solution**:
```bash
# Check media directory permissions
# Verify MEDIA_ROOT in settings.py
# Check file size limits
```

---

## Security Features

✅ **JWT Authentication** - Secure API access with JSON Web Tokens
✅ **Password Hashing** - Industry-standard password hashing
✅ **Age Validation** - Ensures users meet minimum age requirement
✅ **CORS Configuration** - Controlled cross-origin access
✅ **CSRF Protection** - Protection against CSRF attacks
✅ **Environment Variables** - Sensitive data in .env
✅ **SQL Injection Prevention** - MongoEngine ORM protection
✅ **XSS Protection** - Template auto-escaping

---

## Performance Optimization

- **Database Indexing** - Indexes on frequently queried fields
- **Lazy Loading** - Images loaded on demand
- **Caching** - Django cache framework ready
- **Pagination** - API endpoints support pagination
- **Compression** - Gzip compression enabled
- **CDN Ready** - Static files can be served from CDN

---

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## License

This project is licensed under the MIT License - see LICENSE file for details.

---

## Support

For issues, questions, or suggestions:

1. Check the documentation files
2. Review existing issues on GitHub
3. Create a new issue with detailed description
4. Contact the development team

---

## Roadmap

### Upcoming Features

- [ ] Real Razorpay integration
- [ ] Email notifications
- [ ] Push notifications
- [ ] Advanced search and filtering
- [ ] User ratings and reviews
- [ ] Auction system
- [ ] Escrow payments
- [ ] Multi-currency support
- [ ] Mobile app
- [ ] Advanced analytics

---

## Acknowledgments

- Django community for excellent framework
- MongoDB for flexible database
- Django REST Framework for API tools
- All contributors and testers

---

## Quick Links

- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [MongoEngine Documentation](http://mongoengine.org/)
- [MongoDB Documentation](https://docs.mongodb.com/)
- [Razorpay Documentation](https://razorpay.com/docs/)

---

