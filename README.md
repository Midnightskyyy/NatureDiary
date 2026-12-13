# Природный дневник


## Первый запуск

1. Создать пользователя в pgAdmin
Если diary_user ещё не существует:
1.1. Откройте Login/Group Roles → Create → Login/Group Role.
1.2. Во вкладке General укажите diary_user.
1.3. Во вкладке Definition задайте пароль из settings.py (diary_password).
1.4. Во вкладке Privileges включите Can login.
1.5. Нажмите Save.

2. Создать базу данных
В pgAdmin выберите Databases → Create → Database.
- Database — nature_diary_db.
- Owner — diary_user.
Нажмите Save.

```sh
python -m pip install -r requirements.txt
python manage.py migrate
python seed_data.py
python manage.py runserver
python seed_test_users.py
```

Начальные данные находятся в core/data. Команда наполнения обновляет штатные карточки и вопросы 13 учебных тестов по названиям. Отредактированные вручную вопросы этих тестов будут заменены учебной версией. Пользовательские виды, наблюдения, дружеские связи, другие тесты и история результатов сохраняются. Миграция выдаёт подходящие достижения и ранее зарегистрированным пользователям.


