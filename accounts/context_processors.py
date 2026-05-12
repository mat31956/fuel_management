from __future__ import annotations

from .models import Notification


def notifications(request):
    user = getattr(request, 'user', None)
    if not user or not user.is_authenticated:
        return {}

    unread_count = Notification.objects.filter(recipient=user, is_read=False).count()
    latest = (
        Notification.objects.filter(recipient=user)
        .only('id', 'title', 'message', 'url', 'is_read', 'created_at')
        .order_by('-created_at')[:10]
    )

    return {
        'notifications_unread_count': unread_count,
        'notifications_latest': latest,
    }
