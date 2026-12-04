from django.core.management.base import BaseCommand
from catalog.models import Anime, Episode, Genre, Season, Studio


class Command(BaseCommand):
    help = "Добавляет демонстрационные записи каталога (без чужих постеров и видеоматериалов)."

    def handle(self, *args, **options):
        season, _ = Season.objects.get_or_create(name="Лето", year=2025)
        studio, _ = Studio.objects.get_or_create(name="Demo Studio")
        genre_names = ["Приключения", "Фэнтези", "Комедия", "Драма", "Фантастика"]
        genres = {name: Genre.objects.get_or_create(name=name)[0] for name in genre_names}
        sample = [
            ("Звёздный маршрут", "Команда друзей отправляется исследовать далёкие миры и разгадывать тайны старых звёздных карт.", ["Приключения", "Фантастика"], 12),
            ("Город над облаками", "История о городе, который парит над облаками, и юном механике, мечтающем увидеть землю.", ["Фэнтези", "Приключения"], 10),
            ("Кафе после школы", "Несколько школьных друзей находят общий язык, работая в небольшом кафе после занятий.", ["Комедия", "Драма"], 8),
            ("Хранители зелёной долины", "Путешественники защищают необычную долину и её жителей от надвигающейся угрозы.", ["Фэнтези", "Драма"], 11),
        ]
        for title, description, genre_list, episode_count in sample:
            anime, created = Anime.objects.get_or_create(
                title=title,
                defaults={"description": description, "season": season, "studio": studio, "anime_type": "TV", "status": "Вышло"},
            )
            anime.genres.set([genres[name] for name in genre_list])
            for number in range(1, episode_count + 1):
                Episode.objects.get_or_create(anime=anime, number=number, defaults={"title": f"Эпизод {number}"})
        self.stdout.write(self.style.SUCCESS("Демонстрационные данные добавлены или уже существуют."))
