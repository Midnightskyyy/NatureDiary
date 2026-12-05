from django.db import transaction
from django.db.models import F
from .models import Achievement, PointHistory, Profile, Species, UserAchievement


def add_points(user, points, reason, observation=None, quiz=None):
    Profile.objects.filter(user=user).update(points=F('points') + points)
    user.profile.refresh_from_db()
    PointHistory.objects.create(user=user, points=points, reason=reason, related_observation=observation, related_quiz=quiz)
    check_achievements(user)


def activity_counts(user):
    counts = {'points': user.profile.points, 'observations': user.observations.count(),
              'quizzes': user.quiz_results.values('quiz_id').distinct().count(),
              'friends': user.profile.friends.count(), 'registration': 1}
    return counts


def check_achievements(user):
    counts = activity_counts(user)
    for ach in Achievement.objects.all():
        if counts[ach.criterion] >= (ach.points_required if ach.criterion == 'points' else ach.activity_required):
            UserAchievement.objects.get_or_create(user=user, achievement=ach)


def update_species_observation_count(species):
    species = Species.objects.select_for_update().get(pk=species.pk)
    species.observation_count = species.observations.count()
    species.save(update_fields=['observation_count'])


@transaction.atomic
def record_observation(observation):
    """Keep diary entries, statistics and rewards in sync, including on seed retries."""
    update_species_observation_count(observation.species)
    if not PointHistory.objects.filter(user=observation.user, related_observation=observation,
                                       points__gt=0).exists():
        add_points(observation.user, 15, f'Добавлено наблюдение: {observation.species.name}',
                   observation=observation)
