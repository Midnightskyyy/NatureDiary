"""Обновление учебных материалов дневника. Запуск после manage.py migrate."""
import json
import os
from pathlib import Path

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.db import transaction
from core.models import (Answer, Category, Classification, Collection, Continent,
                         Country, Habitat, Quiz, Species)

DATA = Path(__file__).parent / "core" / "data"


def read_rows(name):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


@transaction.atomic
def seed():
    species_rows = read_rows("species")
    categories = {}
    for name in sorted({s["category"] for s in species_rows} | {"Животные"}):
        categories[name], _ = Category.objects.get_or_create(name=name)
    for row in species_rows:
        category = categories[row["category"]]
        kingdom = categories[row["classification"]["kingdom"]]
        if category != kingdom and category.parent_id != kingdom.pk:
            category.parent = kingdom
            category.save(update_fields=["parent"])
        defaults = {k: row[k] for k in ("short_description", "full_description", "rarity", "source_url")}
        defaults["category"] = category
        species, _ = Species.objects.update_or_create(name=row["name"], added_by=None, defaults=defaults)
        if species.image and species.image.name == row.get("retired_image"):
            species.image = ""
            species.save(update_fields=["image"])
        if row.get("img") and not species.image:
            species.image = row["img"]
            species.save(update_fields=["image"])
        Classification.objects.update_or_create(species=species, defaults=row["classification"])
        for field, model in (("habitats", Habitat), ("continents", Continent), ("countries", Country)):
            values = [model.objects.get_or_create(name=n)[0] for n in row[field]]
            getattr(species, field).set(values)
    for name in ("Тундра", "Пустыня", "Степь", "Горы", "Лес", "Болото", "Луг", "Водоём"):
        Habitat.objects.get_or_create(name=name)

    for row in read_rows("quizzes"):
        defaults = {k: row[k] for k in ("description", "image", "difficulty")}
        quiz, _ = Quiz.objects.update_or_create(title=row["title"], defaults=defaults)
        existing = list(quiz.questions.order_by("pk"))
        for index, item in enumerate(row["questions"]):
            question = existing[index] if index < len(existing) else quiz.questions.model(quiz=quiz)
            question.text = item["text"]
            question.image = item.get("image", "")
            question.save()
            answers = list(question.answers.order_by("pk"))
            for position, text in enumerate(item["answers"]):
                answer = answers[position] if position < len(answers) else Answer(question=question)
                answer.text = text
                answer.is_correct = position == item["correct"]
                answer.save()
            question.answers.filter(pk__in=[a.pk for a in answers[len(item["answers"]):]]).delete()
        quiz.questions.filter(pk__in=[q.pk for q in existing[len(row["questions"]):]]).delete()

    for item in read_rows("collections"):
        Collection.objects.update_or_create(name=item["name"], defaults=item)
    print(f"Готово: {len(species_rows)} карточек, {Country.objects.count()} стран, "
          f"{len(read_rows('quizzes'))} тестов.")


if __name__ == "__main__":
    seed()
