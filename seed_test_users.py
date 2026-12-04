import os
import django
from django.db import transaction

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth.models import User
from core.activity import check_achievements, record_observation
from core.models import Species, Observation, Chat, Message, DiscussionPost, FriendRequest


def create_users():
    users_data = [
        {"username": "ivan_nature", "email": "ivan@example.com", "password": "test12345"},
        {"username": "anna_birds", "email": "anna@example.com", "password": "test12345"},
        {"username": "max_forest", "email": "max@example.com", "password": "test12345"},
    ]
    users = []
    for data in users_data:
        user, created = User.objects.get_or_create(username=data["username"])
        if created:
            user.set_password(data["password"])
            user.email = data["email"]
            user.save()
        users.append(user)
    return users


def make_friends(users):
    ivan, anna, max_user = users
    ivan.profile.friends.add(anna.profile)
    anna.profile.friends.add(ivan.profile)
    check_achievements(ivan)
    check_achievements(anna)
    # Макс отправил запрос Ивану (висит в оповещениях)
    FriendRequest.objects.get_or_create(from_user=max_user, to_user=ivan, defaults={"is_accepted": False})


def create_chat_and_messages(users):
    ivan, anna, _ = users
    
    # Ищем чат, где участвуют ровно Иван и Анна
    chat = Chat.objects.filter(participants=ivan).filter(participants=anna).first()
    
    # Если такого чата нет — создаём новый
    if not chat:
        chat = Chat.objects.create()
        chat.participants.add(ivan, anna)
    
    # Проверяем, есть ли уже сообщения. Если нет — добавляем.
    messages = [
        (ivan, "Привет! Видел сегодня синицу в парке, красивая."),
        (anna, "Привет! А я вчера слышала соловья, прямо под окнами поёт."),
        (ivan, "Круто! Надо будет тоже сходить послушать."),
        (anna, "Давай в выходные? Возьмём бинокли и прогуляемся."),
    ]
    for sender, text in messages:
        if not chat.messages.filter(sender=sender, text=text).exists():
            Message.objects.create(chat=chat, sender=sender, text=text)
def create_observations(users):
    ivan, anna, _ = users
    examples = [
        (ivan, "Большая синица", "Парк Горького", "Клевала семечки из кормушки."),
        (anna, "Обыкновенная лисица", "Лесопарк", "Видела рыжую лису на опушке."),
        (anna, "Берёза повислая", "Двор", "Собрала почки для чая."),
    ]
    for user, name, location, notes in examples:
        species = Species.objects.get(name=name, added_by=None)
        fields = dict(user=user, species=species, location=location, notes=notes)
        observation = Observation.objects.filter(**fields).first()
        if observation is None:
            observation = Observation.objects.create(**fields)
        record_observation(observation)


def create_discussion_post(users):
    ivan, anna, max_user = users
    
    # Список комментариев: (Название вида, Пользователь, Текст)
    posts_data = [
        ("Большая синица", ivan, "Сегодня насыпал в кормушку семечек, синицы сразу прилетели. Советую всем!"),
        ("Большая синица", anna, "А у меня они каждое утро на балконе — очень забавно наблюдать, как они дерутся за сало."),
        ("Обыкновенная лисица", anna, "Видела рыжую лису на опушке леса. Она долго смотрела на меня, а потом убежала."),
        ("Белый гриб", max_user, "Нашёл в лесу огромный боровик! Шляпка была размером с ладонь. Жаль, фото не сделал."),
        ("Белый гриб", ivan, "В этом году белых грибов много, главное — не спутать с горьким желчным грибом."),
        ("Божья коровка семиточечная", anna, "Дети обожают их рассматривать. Рассказала им, что они едят тлю — теперь берегут каждую."),
        ("Ландыш майский", ivan, "Красиво цветёт, но не забывайте, что он ядовит! Собирать букеты лучше в перчатках."),
        ("Амурский тигр", max_user, "Посмотрел документалку про амурских тигров. Восхищаюсь работой инспекторов, которые их охраняют."),
        ("Кувшинка белая", anna, "На нашем пруду зацвели кувшинки. Очень красиво, но заходить в воду нельзя — это заповедная зона."),
        ("Росянка круглолистная", ivan, "Нашёл на болоте целую поляну росянки. Удивительное растение — листья блестят, как роса, а на самом деле это клей."),
        ("Обыкновенная щука", max_user, "Поймал щуку на спиннинг! Весила 3 кг, отпустил обратно. Клюёт на блесну в зарослях."),
        ("Травяная лягушка", anna, "Весной у нас на даче целый хор лягушек. Громко, но зато комаров меньше."),
        ("Ромашка аптечная", ivan, "Собрал ромашку для чая. Главное — не путать с пахучей ромашкой, которая без запаха."),
        ("Ель европейская", max_user, "У нас во дворе растёт огромная ель. Зимой она как новогодняя открытка."),
    ]

    created_count = 0
    for species_name, user, text in posts_data:
        species = Species.objects.filter(name=species_name, added_by=None).first()
        if species:
            # Не создаём дубликат, если такой комментарий уже есть
            if not DiscussionPost.objects.filter(species=species, user=user, text=text).exists():
                DiscussionPost.objects.create(species=species, user=user, text=text)
                created_count += 1
                print(f"💬 Комментарий к «{species_name}» от {user.username}")

    print(f"✅ Создано комментариев: {created_count}")


@transaction.atomic
def seed():
    if not Species.objects.filter(name="Большая синица", added_by=None).exists():
        raise RuntimeError("Сначала загрузите каталог командой python seed_data.py")
    print("Создаем тестовых пользователей...")
    users = create_users()
    print("Подружим пользователей...")
    list(User.objects.select_for_update().filter(pk__in=[u.pk for u in users]).order_by("pk"))
    make_friends(users)
    print("Создаем чат и сообщения...")
    create_chat_and_messages(users)
    print("Добавляем наблюдения...")
    create_observations(users)
    print("Добавляем комментарий...")
    create_discussion_post(users)
    print("Готово! Тестовые аккаунты: ivan_nature, anna_birds, max_forest (пароль: test12345)")


if __name__ == "__main__":
    seed()