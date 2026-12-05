from .models import DiscussionPost, FriendRequest, Message


def unread_counts(request):
    user = request.user
    if not user.is_authenticated:
        return {}
    messages = Message.objects.filter(chat__participants=user, is_read=False).exclude(sender=user)
    invitations = FriendRequest.objects.filter(to_user=user, is_accepted=False, is_rejected=False,
                                              notification_seen=False)
    replies = DiscussionPost.objects.filter(parent__user=user, notification_seen=False).exclude(user=user)
    chats = messages.count()
    alerts = invitations.count() + replies.count()
    return {'unread_chats': chats, 'unread_alerts': alerts, 'notifications_total': chats + alerts}
