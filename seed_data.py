import os
import django
from django.core.files.base import ContentFile

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from core.models import (
    Category, Species, Classification, Continent, Habitat, Country,
    Quiz, Question, Answer, Achievement, Collection
)


def seed():
        # Удаляем устаревшие подборки с by_class
    Collection.objects.filter(criterion_type='by_class').delete()
    print("Начинаем наполнение базы...")

    # ============================================================
    # 1. КАТЕГОРИИ
    # ============================================================
    categories_data = ['Животные', 'Насекомые', 'Растения']
    categories = {}
    for cat_name in categories_data:
        cat, _ = Category.objects.get_or_create(name=cat_name)
        categories[cat_name] = cat
    print("✅ Категории готовы.")

    # ============================================================
    # 2. СПРАВОЧНИКИ
    # ============================================================
    continents_data = ['Евразия', 'Африка', 'Северная Америка', 'Южная Америка', 'Австралия', 'Антарктида']
    continents = {}
    for name in continents_data:
        obj, _ = Continent.objects.get_or_create(name=name)
        continents[name] = obj

    habitats_data = ['Лес', 'Степь', 'Пустыня', 'Болото', 'Горы', 'Луг', 'Водоём', 'Тундра']
    habitats = {}
    for name in habitats_data:
        obj, _ = Habitat.objects.get_or_create(name=name)
        habitats[name] = obj

    countries_data = [
    'Россия', 'Китай', 'Индия', 'США', 'Бразилия', 'Германия', 'Франция', 'Австралия',
    'Канада', 'Япония', 'Великобритания', 'Италия', 'Испания', 'Мексика', 'Аргентина',
    'ЮАР', 'Египет', 'Турция', 'Казахстан', 'Украина', 'Беларусь', 'Польша', 'Швеция',
    'Норвегия', 'Финляндия', 'Индонезия', 'Новая Зеландия', 'Чили', 'Перу', 'Колумбия'
    ]    
    countries = {}
    for name in countries_data:
        obj, _ = Country.objects.get_or_create(name=name)
        countries[name] = obj
    print("✅ Справочники ареала готовы.")

    # ============================================================
    # 3. ВИДЫ
    # ============================================================
    species_data = [
        {
            'name': 'Большая синица',
            'category': 'Животные',
            'short_description': 'Мелкая птица с жёлтой грудью и чёрной головой.',
            'full_description': 'Большая синица — самая крупная синица в Европе. Длина тела 13–17 см. Обитает в лесах, парках и садах.',
            'img': 'species/tit.jpeg',
            'rarity': 2,
            'classification': {
                'kingdom': 'Животные', 'phylum': 'Хордовые', 'class_name': 'Птицы',
                'order': 'Воробьинообразные', 'family': 'Синицевые', 'genus': 'Синицы',
                'species_name': 'Parus major'
            },
            'continents': ['Евразия'], 'habitats': ['Лес', 'Луг'], 'countries': ['Россия', 'Германия'],
        },
        {
            'name': 'Обыкновенный снегирь',
            'category': 'Животные',
            'short_description': 'Певчая птица с ярко-красной грудью у самцов.',
            'full_description': 'Снегирь — небольшая птица семейства вьюрковых. Длина тела 15–19 см. Питается семенами и ягодами.',
            'img': 'species/bullfinch.jpeg',
            'rarity': 3,
            'classification': {
                'kingdom': 'Животные', 'phylum': 'Хордовые', 'class_name': 'Птицы',
                'order': 'Воробьинообразные', 'family': 'Вьюрковые', 'genus': 'Снегири',
                'species_name': 'Pyrrhula pyrrhula'
            },
            'continents': ['Евразия'], 'habitats': ['Лес'], 'countries': ['Россия'],
        },
        {
            'name': 'Дрозд-рябинник',
            'category': 'Животные',
            'short_description': 'Крупный дрозд с пятнистой грудью.',
            'full_description': 'Дрозд-рябинник — один из самых распространённых дроздов. Длина тела 22–27 см.',
            'img': 'species/thrush.jpeg',
            'rarity': 2,
            'classification': {
                'kingdom': 'Животные', 'phylum': 'Хордовые', 'class_name': 'Птицы',
                'order': 'Воробьинообразные', 'family': 'Дроздовые', 'genus': 'Дрозды',
                'species_name': 'Turdus pilaris'
            },
            'continents': ['Евразия'], 'habitats': ['Лес', 'Луг'], 'countries': ['Россия'],
        },
        {
            'name': 'Божья коровка семиточечная',
            'category': 'Насекомые',
            'short_description': 'Жук с ярко-красными надкрыльями и семью точками.',
            'full_description': 'Семиточечная божья коровка — широко распространённый жук. Питается тлёй.',
            'img': 'species/ladybug.jpeg',
            'rarity': 1,
            'classification': {
                'kingdom': 'Животные', 'phylum': 'Членистоногие', 'class_name': 'Насекомые',
                'order': 'Жесткокрылые', 'family': 'Божьи коровки', 'genus': 'Coccinella',
                'species_name': 'Coccinella septempunctata'
            },
            'continents': ['Евразия', 'Северная Америка'], 'habitats': ['Лес', 'Луг'], 'countries': ['Россия', 'США'],
        },
        {
            'name': 'Муравей рыжий лесной',
            'category': 'Насекомые',
            'short_description': 'Строит крупные муравейники из веточек и хвои.',
            'full_description': 'Рыжий лесной муравей — один из самых распространённых видов муравьёв в лесах Европы.',
            'img': 'species/ant.jpeg',
            'rarity': 2,
            'classification': {
                'kingdom': 'Животные', 'phylum': 'Членистоногие', 'class_name': 'Насекомые',
                'order': 'Перепончатокрылые', 'family': 'Муравьи', 'genus': 'Formica',
                'species_name': 'Formica rufa'
            },
            'continents': ['Евразия'], 'habitats': ['Лес'], 'countries': ['Россия', 'Германия'],
        },
        {
            'name': 'Бабочка-крапивница',
            'category': 'Насекомые',
            'short_description': 'Дневная бабочка с оранжевым узором на крыльях.',
            'full_description': 'Крапивница — одна из самых известных дневных бабочек. Размах крыльев 40–50 мм.',
            'img': 'species/butterfly.jpeg',
            'rarity': 1,
            'classification': {
                'kingdom': 'Животные', 'phylum': 'Членистоногие', 'class_name': 'Насекомые',
                'order': 'Чешуекрылые', 'family': 'Нимфалиды', 'genus': 'Aglais',
                'species_name': 'Aglais urticae'
            },
            'continents': ['Евразия'], 'habitats': ['Лес', 'Луг'], 'countries': ['Россия'],
        },
        {
            'name': 'Ромашка аптечная',
            'category': 'Растения',
            'short_description': 'Травянистое растение с белыми лепестками и жёлтой серединкой.',
            'full_description': 'Ромашка аптечная — однолетнее травянистое растение. Высота 20–60 см. Используется в медицине.',
            'img': 'species/chamomile.jpeg',
            'rarity': 1,
            'classification': {
                'kingdom': 'Растения', 'phylum': 'Цветковые', 'class_name': 'Двудольные',
                'order': 'Астроцветные', 'family': 'Астровые', 'genus': 'Ромашка',
                'species_name': 'Matricaria chamomilla'
            },
            'continents': ['Евразия'], 'habitats': ['Луг', 'Степь'], 'countries': ['Россия', 'Германия'],
        },
        {
            'name': 'Одуванчик лекарственный',
            'category': 'Растения',
            'short_description': 'Растение с жёлтыми цветками и пушистыми семенами.',
            'full_description': 'Одуванчик лекарственный — многолетнее травянистое растение. Высота 10–30 см.',
            'img': 'species/dandelion.jpeg',
            'rarity': 1,
            'classification': {
                'kingdom': 'Растения', 'phylum': 'Цветковые', 'class_name': 'Двудольные',
                'order': 'Астроцветные', 'family': 'Астровые', 'genus': 'Одуванчик',
                'species_name': 'Taraxacum officinale'
            },
            'continents': ['Евразия', 'Северная Америка'], 'habitats': ['Луг', 'Степь', 'Лес'], 'countries': ['Россия', 'США'],
        },
        {
            'name': 'Клевер луговой',
            'category': 'Растения',
            'short_description': 'Кормовое растение с розовыми соцветиями.',
            'full_description': 'Клевер луговой — многолетнее травянистое растение. Используется как кормовая культура и медонос.',
            'img': 'species/clover.jpeg',
            'rarity': 1,
            'classification': {
                'kingdom': 'Растения', 'phylum': 'Цветковые', 'class_name': 'Двудольные',
                'order': 'Бобовоцветные', 'family': 'Бобовые', 'genus': 'Клевер',
                'species_name': 'Trifolium pratense'
            },
            'continents': ['Евразия'], 'habitats': ['Луг', 'Степь'], 'countries': ['Россия', 'Германия'],
        },
    ]

    for sp in species_data:
        obj, created = Species.objects.get_or_create(
            name=sp['name'],
            defaults={
                'category': categories[sp['category']],
                'short_description': sp['short_description'],
                'full_description': sp['full_description'],
                'rarity': sp['rarity'],
            }
        )
        if not created:
            # Обновляем категорию, если вид уже существует
            obj.category = categories[sp['category']]
            obj.short_description = sp['short_description']
            obj.full_description = sp['full_description']
            obj.rarity = sp['rarity']
            obj.save()

        if created or not obj.image:
            obj.image = sp['img']
            obj.save()

        Classification.objects.update_or_create(species=obj, defaults=sp['classification'])
        obj.continents.set([continents[n] for n in sp['continents']])
        obj.habitats.set([habitats[n] for n in sp['habitats']])
        obj.countries.set([countries[n] for n in sp['countries']])
        print(f"✅ Вид: {sp['name']}")

    # ============================================================
    # 4. ТЕСТЫ
    # ============================================================
    print("\nСоздаем тесты...")
    quizzes_data = [
        {
            'title': 'Птицы средней полосы',
            'description': 'Проверьте знания о птицах.',
            'difficulty': 'easy',
            'questions': [
                ('Какая птица имеет ярко-красную грудь?', ['Снегирь', 'Синица', 'Воробей', 'Дятел'], 0),
                ('Какая птица строит гнездо в дупле?', ['Синица', 'Дятел', 'Сорока', 'Снегирь'], 0),
                ('Какая птица считается символом мудрости?', ['Сова', 'Ворон', 'Орёл', 'Сокол'], 0),
                ('Какая птица не умеет летать?', ['Пингвин', 'Страус', 'Курица', 'Индейка'], 0),
                ('У какой птицы самый длинный хвост?', ['Павлин', 'Фазан', 'Сорока', 'Попугай'], 0),
            ]
        },
        {
            'title': 'Мир насекомых',
            'description': 'Узнайте больше о насекомых.',
            'difficulty': 'medium',
            'questions': [
                ('Сколько точек у семиточечной божьей коровки?', ['Семь', 'Пять', 'Двенадцать', 'Девять'], 0),
                ('Какое насекомое строит муравейники?', ['Муравей', 'Пчела', 'Бабочка', 'Жук'], 0),
                ('Какое насекомое производит мёд?', ['Пчела', 'Оса', 'Шмель', 'Муха'], 0),
                ('Сколько ног у насекомых?', ['Шесть', 'Восемь', 'Десять', 'Четыре'], 0),
                ('Какое насекомое превращается в бабочку?', ['Гусеница', 'Личинка', 'Куколка', 'Червь'], 0),
            ]
        },
        {
            'title': 'Растения и цветы',
            'description': 'Проверьте знания о флоре.',
            'difficulty': 'easy',
            'questions': [
                ('Какое растение имеет белые лепестки?', ['Ромашка', 'Роза', 'Тюльпан', 'Василёк'], 0),
                ('Какое растение называют "солнечным цветком"?', ['Подсолнух', 'Одуванчик', 'Ромашка', 'Лютик'], 0),
                ('Какое дерево — символ России?', ['Берёза', 'Дуб', 'Сосна', 'Клён'], 0),
                ('Какое растение имеет колючки?', ['Кактус', 'Роза', 'Шиповник', 'Все вышеперечисленные'], 0),
                ('Какое растение цветёт весной первым?', ['Подснежник', 'Ромашка', 'Роза', 'Астра'], 0),
            ]
        },
        {
            'title': 'Экология и природа',
            'description': 'Как мы можем помочь природе?',
            'difficulty': 'hard',
            'questions': [
                ('Что нужно делать с мусором?', ['Сортировать и перерабатывать', 'Сжигать', 'Выбрасывать в реку', 'Закапывать'], 0),
                ('Что такое Красная книга?', ['Список редких видов', 'Книга рекордов', 'Учебник биологии', 'Сборник сказок'], 0),
                ('Какой газ выделяют растения?', ['Кислород', 'Углекислый газ', 'Азот', 'Водород'], 0),
                ('Что такое заповедник?', ['Территория, где охраняется природа', 'Место для отдыха', 'Парк аттракционов', 'Зоопарк'], 0),
                ('Какой источник энергии возобновляемый?', ['Солнечная энергия', 'Нефть', 'Уголь', 'Газ'], 0),
            ]
        },
        {
            'title': 'Грибы и ягоды',
            'description': 'Съедобные и ядовитые обитатели леса.',
            'difficulty': 'medium',
            'questions': [
                ('Какой гриб ядовитый?', ['Бледная поганка', 'Белый гриб', 'Лисичка', 'Подберёзовик'], 0),
                ('Какой гриб растёт под берёзой?', ['Подберёзовик', 'Подосиновик', 'Белый гриб', 'Маслёнок'], 0),
                ('Какая ягода ядовитая?', ['Волчья ягода', 'Земляника', 'Малина', 'Черника'], 0),
                ('Какой гриб имеет ярко-оранжевую шляпку?', ['Лисичка', 'Сыроежка', 'Мухомор', 'Опёнок'], 0),
                ('Какой гриб самый дорогой?', ['Трюфель', 'Белый гриб', 'Шампиньон', 'Вешенка'], 0),
            ]
        }
    ]

    for q_data in quizzes_data:
        quiz, _ = Quiz.objects.get_or_create(
            title=q_data['title'],
            defaults={
                'description': q_data['description'],
                'difficulty': q_data['difficulty'],
            }
        )
        if quiz.questions.exists():
            quiz.questions.all().delete()

        for q_text, answers_list, correct_idx in q_data['questions']:
            question = Question.objects.create(quiz=quiz, text=q_text)
            for i, ans_text in enumerate(answers_list):
                Answer.objects.create(question=question, text=ans_text, is_correct=(i == correct_idx))
        print(f"✅ Тест '{q_data['title']}' создан.")

    # ============================================================
    # 5. ДОСТИЖЕНИЯ
    # ============================================================
    achievements_data = [
        {'name': 'Новичок', 'description': 'Начните свой путь натуралиста', 'icon': '🌱', 'points_required': 0},
        {'name': 'Исследователь', 'description': 'Заработайте 50 баллов', 'icon': '🔍', 'points_required': 50},
        {'name': 'Натуралист', 'description': 'Заработайте 150 баллов', 'icon': '🌿', 'points_required': 150},
        {'name': 'Эксперт', 'description': 'Заработайте 300 баллов', 'icon': '🦉', 'points_required': 300},
    ]
    for ach in achievements_data:
        Achievement.objects.get_or_create(name=ach['name'], defaults=ach)
    print("✅ Достижения готовы.")

    # ============================================================
    # 6. ПОДБОРКИ
    # ============================================================
    collections_data = [
        {'name': 'Все животные', 'description': 'Птицы и млекопитающие', 'criterion_type': 'by_text', 'criterion_value': 'Животные'},
        {'name': 'Все насекомые', 'description': 'Насекомые на сайте', 'criterion_type': 'by_text', 'criterion_value': 'Насекомые'},
        {'name': 'Все растения', 'description': 'Растения на сайте', 'criterion_type': 'by_text', 'criterion_value': 'Растения'},
        {'name': 'Обитатели Евразии', 'description': 'Организмы Евразии', 'criterion_type': 'by_text', 'criterion_value': 'Евразия'},
        {'name': 'Лесные обитатели', 'description': 'Организмы лесов', 'criterion_type': 'by_text', 'criterion_value': 'Лес'},
        {'name': 'Редкие виды', 'description': 'Редкость 3+', 'criterion_type': 'by_rarity', 'criterion_value': '3'},
    ]
    for coll in collections_data:
        Collection.objects.get_or_create(
            name=coll['name'],
            defaults={
                'description': coll['description'],
                'criterion_type': coll['criterion_type'],
                'criterion_value': coll['criterion_value'],
            }
        )
    print("✅ Подборки готовы.")

    print("\n🎉 Наполнение завершено!")


if __name__ == '__main__':
    seed()