from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import render
from users.models_notification import Notification


class NotificationListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get user's notifications"""
        user = request.user
        notifications = Notification.objects(user=user).order_by("-created_at")
        
        data = []
        for notif in notifications:
            # Get payment_info - handle both new and old notifications
            payment_info = None
            if hasattr(notif, 'payment_info'):
                payment_info = notif.payment_info if notif.payment_info else None
            else:
                # For old notifications without payment_info field, try to get it
                payment_info = getattr(notif, 'payment_info', None)
            
            notification_data = {
                'id': str(notif.id),
                'title': notif.title,
                'message': notif.message,
                'type': notif.notification_type,
                'related_id': notif.related_id,
                'payment_info': payment_info,
                'is_read': notif.is_read,
                'created_at': notif.created_at.isoformat()
            }
            data.append(notification_data)
        
        return Response(data)


class MarkNotificationReadAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, notification_id):
        """Mark notification as read"""
        user = request.user
        notification = Notification.objects(id=notification_id, user=user).first()
        
        if not notification:
            return Response({'error': 'Notification not found'}, status=404)
        
        notification.is_read = True
        notification.save()
        
        return Response({'message': 'Notification marked as read'})


def notification_list_view(request):
    """Render the notifications page. Data is fetched via the API using JWT auth."""
    return render(request, 'users/notifications.html')
