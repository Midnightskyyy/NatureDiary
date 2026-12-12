"""Carry the route on each link, independently of other tabs or requests."""
from urllib.parse import unquote, urlsplit

from django.core import signing
from django.urls import reverse


# Main sections start a new navigation branch, even for old bookmarked links.
ROOTS = frozenset({
    'home', 'profile', 'catalog', 'diary', 'quiz_list', 'chat_list',
    'notifications', 'achievements', 'search', 'friends_list',
})


LABELS = {
    'home': 'Главная', 'catalog': 'Каталог', 'collections': 'Подборки',
    'diary': 'Дневник', 'add_observation': 'Добавить наблюдение',
    'delete_observation': 'Удалить наблюдение', 'create_species': 'Создать новый организм',
    'profile': 'Мой профиль', 'edit_profile': 'Редактировать профиль',
    'point_history': 'История баллов', 'search': 'Результаты поиска',
    'notifications': 'Оповещения', 'chat_list': 'Общение', 'friends_list': 'Друзья',
    'achievements': 'Достижения', 'quiz_list': 'Тесты', 'quiz_result': 'Результат',
}


def label(context):
    name = context['request'].resolver_match.url_name
    if name == 'collection_detail' and context.get('collection'):
        return context['collection'].name
    if name == 'species_detail' and context.get('species'):
        return context['species'].name
    if name == 'user_profile' and context.get('profile_user'):
        return 'Профиль ' + context['profile_user'].username
    if name == 'chat_view' and context.get('friend'):
        return 'Чат с ' + context['friend'].username
    if name == 'quiz_detail' and context.get('quiz'):
        return context['quiz'].title
    return LABELS.get(name)


def salt(request):
    return f'diary.navigation.v1.{request.user.pk}'


def parents(request):
    if request.resolver_match.url_name in ROOTS:
        return []
    if not hasattr(request, '_parents'):
        token = request.GET.get('trail')
        request._parents = []
        if token and len(token) <= 4096:
            try:
                target, steps = signing.loads(token, salt=salt(request))
                if unquote(target) == request.path:
                    request._parents = steps
            except signing.BadSignature:
                pass
    return request._parents


def link(request, url, steps):
    path = urlsplit(url).path
    for index, (previous, _) in enumerate(steps):
        if urlsplit(previous).path == path:
            steps = steps[:index]
            break
    if not steps:
        return url
    token = signing.dumps([path, steps[-8:]], salt=salt(request), compress=True)
    return url + ('&' if '?' in url else '?') + 'trail=' + token


def onward(request, url, title):
    steps = parents(request)
    if title:
        query = request.GET.copy()
        for key in list(query):
            if key not in {'page', 'q', 'type', 'sort', 'passed', 'species', 'category',
                           'countries', 'continents', 'habitats'}:
                del query[key]
        current = request.get_full_path().split('?')[0] + ('?' + query.urlencode() if query else '')
        steps = steps + [(current, title)]
    return link(request, url, steps)


def quiz_result_url(request, quiz, result):
    return onward(request, reverse('quiz_result', args=[result.pk]), quiz.title)
