from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from users.models import User
from artworks.models import Artwork
from marketplace.models import Listing, Transaction


@staff_member_required
def admin_dashboard(request):
    """Admin dashboard view"""
    context = {
        'total_users': User.objects.count(),
        'total_artworks': Artwork.objects.count(),
        'total_listings': Listing.objects.count(),
        'active_listings': Listing.objects(is_active=True).count(),
        'total_transactions': Transaction.objects.count(),
    }
    return render(request, 'adminpanel/dashboard.html', context)
