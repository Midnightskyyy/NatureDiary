from django.db import migrations


def install(apps, schema_editor):
    Badge = apps.get_model("core", "Achievement")
    Earned = apps.get_model("core", "UserAchievement")
    Profile = apps.get_model("core", "Profile")
    badges = [
        ("Новичок", "Зарегистрируйтесь в дневнике", "🌱", "registration", 1),
        ("Первый след", "Добавьте первое наблюдение", "🐾", "observations", 1),
        ("Полевой дневник", "Добавьте 10 наблюдений", "📓", "observations", 10),
        ("Кругозор", "Пройдите три разных теста", "📚", "quizzes", 3),
        ("Единомышленники", "Добавьте первого друга", "🤝", "friends", 1),
        ("Кружок натуралистов", "Добавьте пять друзей", "🌳", "friends", 5),
    ]
    for name, threshold, icon in [("Исследователь", 50, "🔍"), ("Натуралист", 150, "🌿"),
                                  ("Эксперт", 300, "🦉"), ("Знаток", 500, "🏆")]:
        Badge.objects.update_or_create(name=name, defaults=dict(icon=icon, criterion="points",
            description=f"Заработайте {threshold} баллов", points_required=threshold))
    for name, desc, icon, criterion, threshold in badges:
        Badge.objects.update_or_create(name=name, defaults=dict(description=desc, icon=icon,
            criterion=criterion, activity_required=threshold, points_required=0))
    all_badges = list(Badge.objects.all())
    for profile in Profile.objects.iterator():
        counts = dict(points=profile.points, registration=1, friends=profile.friends.count(),
            observations=profile.user.observations.count(),
            quizzes=profile.user.quiz_results.values("quiz_id").distinct().count())
        for badge in all_badges:
            threshold = badge.points_required if badge.criterion == "points" else badge.activity_required
            if counts[badge.criterion] >= threshold:
                Earned.objects.get_or_create(user_id=profile.user_id, achievement=badge)


class Migration(migrations.Migration):
    dependencies = [("core", "0006_achievement_activity_required_achievement_criterion_and_more")]
    operations = [migrations.RunPython(install, migrations.RunPython.noop)]
