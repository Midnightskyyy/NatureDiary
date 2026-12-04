from django.db.models import Q
from .models import FriendRequest, Chat, DiscussionPost


def notifications_count(request):
    """
    Возвращает общее количество непрочитанных уведомлений:
    - Запросы в друзья
    - Непрочитанные сообщения в чатах
    - Ответы на мои сообщения в обсуждениях
    """
    if not request.user.is_authenticated:
        return {'notifications_total': 0}
    
    user = request.user
    
    # 1. Запросы в друзья
    friend_requests_count = FriendRequest.objects.filter(
        to_user=user, is_accepted=False, is_rejected=False
    ).count()
    
    # 2. Непрочитанные сообщения в чатах
    unread_chats_count = 0
    for chat in user.chats.all():
        unread_chats_count += chat.unread_count(user)
    
    # 3. Ответы на мои сообщения в обсуждениях (новые, с момента последнего визита)
    # Упрощённо: считаем все ответы на мои посты, где я не автор
    replies_count = DiscussionPost.objects.filter(
        parent__user=user
    ).exclude(user=user).count()
    
    total = friend_requests_count + unread_chats_count + replies_count
    
    return {
        'notifications_total': total,
        'friend_requests_count': friend_requests_count,
        'unread_chats_count': unread_chats_count,
        'replies_count': replies_count,
    }