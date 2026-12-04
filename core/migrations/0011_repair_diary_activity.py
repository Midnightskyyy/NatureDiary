from django.db import migrations
from django.db.models import Count, F


def repair(apps, schema_editor):
    Species = apps.get_model('core', 'Species')
    Observation = apps.get_model('core', 'Observation')
    Profile = apps.get_model('core', 'Profile')
    History = apps.get_model('core', 'PointHistory')
    Award = apps.get_model('core', 'UserAchievement')
    Badge = apps.get_model('core', 'Achievement')
    Species.objects.filter(image='species/shrenk.jpeg').update(image='species/tulip.jpeg')
    for item in Species.objects.annotate(actual=Count('observations')).exclude(observation_count=F('actual')):
        Species.objects.filter(pk=item.pk).update(observation_count=item.actual)

    # Preserve independent awards, including points for tests and user-created species.
    for obs in Observation.objects.select_related('species').iterator():
        if History.objects.filter(user_id=obs.user_id, related_observation_id=obs.pk, points__gt=0).exists():
            continue
        entry = History.objects.create(user_id=obs.user_id, related_observation_id=obs.pk,
                                       points=15, reason=f'Добавлено наблюдение: {obs.species.name}')
        History.objects.filter(pk=entry.pk).update(created_at=obs.observed_at)
        Profile.objects.filter(user_id=obs.user_id).update(points=F('points') + 15)

    badges = list(Badge.objects.all())
    for profile in Profile.objects.select_related('user').iterator():
        counts = dict(points=profile.points, registration=1, friends=profile.friends.count(),
                      observations=profile.user.observations.count(),
                      quizzes=profile.user.quiz_results.values('quiz_id').distinct().count())
        for badge in badges:
            required = badge.points_required if badge.criterion == 'points' else badge.activity_required
            if counts[badge.criterion] >= required:
                Award.objects.get_or_create(user_id=profile.user_id, achievement_id=badge.pk)


class Migration(migrations.Migration):
    dependencies = [('core', '0010_notification_seen')]
    operations = [migrations.RunPython(repair, migrations.RunPython.noop)]
