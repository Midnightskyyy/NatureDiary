import os
import json
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from core.models import Species
from pathlib import Path

# Путь к JSON-файлу
JSON_PATH = Path(__file__).parent / "core" / "data" / "species.json"

def sync():
    print("Читаем JSON...")
    with open(JSON_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)

    print("Обновляем описания в JSON из базы...")
    updated_count = 0
    for item in data:
        name = item.get("name")
        try:
            species = Species.objects.get(name=name)
            if species.full_description and species.full_description != item.get("full_description"):
                item["full_description"] = species.full_description
                updated_count += 1
                print(f"✅ {name}")
        except Species.DoesNotExist:
            print(f"⚠️ Не найден в базе: {name}")

    print(f"\nСохраняем JSON (обновлено {updated_count} записей)...")
    with open(JSON_PATH, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print("🎉 Готово! JSON синхронизирован с базой.")

if __name__ == '__main__':
    sync()