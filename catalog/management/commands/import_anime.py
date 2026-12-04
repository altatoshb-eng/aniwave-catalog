from django.core.management.base import BaseCommand

from catalog import jikan
from catalog.models import Anime, Episode, Genre, Season, Studio


class Command(BaseCommand):
    help = "Импортирует аниме (описание, постер, трейлер) из открытой базы Jikan / MyAnimeList."

    def add_arguments(self, parser):
        parser.add_argument("--source", choices=["top", "airing", "now"], default="top",
                            help="top — лучшие, airing — популярные онгоинги, now — текущий сезон")
        parser.add_argument("--pages", type=int, default=2, help="Сколько страниц по 25 аниме загрузить")
        parser.add_argument("--search", help="Найти и добавить конкретное аниме по названию")
        parser.add_argument("--update", action="store_true", help="Перезаписать данные уже импортированных аниме (по умолчанию они пропускаются)")
        parser.add_argument("--episodes-cap", type=int, default=24, help="Максимум серий, создаваемых для одного аниме")

    def handle(self, *args, **options):
        items = []
        if options["search"]:
            data = jikan.fetch("/anime", {"q": options["search"], "limit": 5, "sfw": "true"})
            items = (data or {}).get("data", [])
        else:
            path, params = {
                "top": ("/top/anime", {"sfw": "true"}),
                "airing": ("/top/anime", {"sfw": "true", "filter": "airing"}),
                "now": ("/seasons/now", {"sfw": "true"}),
            }[options["source"]]
            for page in range(1, max(options["pages"], 1) + 1):
                data = jikan.fetch(path, {**params, "page": page, "limit": 25})
                if not data:
                    self.stderr.write(self.style.WARNING(f"Страница {page}: Jikan не ответил, останавливаюсь."))
                    break
                items.extend(data.get("data", []))
                if not (data.get("pagination") or {}).get("has_next_page"):
                    break

        created = updated = skipped = 0
        for item in items:
            info = jikan.parse_item(item)
            if not info:
                skipped += 1
                continue
            existing = Anime.objects.filter(mal_id=info["mal_id"]).first() or Anime.objects.filter(title=info["title"], mal_id__isnull=True).first()
            if existing and not options["update"]:
                skipped += 1
                continue
            season, _ = Season.objects.get_or_create(name=info["season"][0], year=info["season"][1])
            studio = Studio.objects.get_or_create(name=info["studio"])[0] if info["studio"] else None
            anime = existing
            fields = {
                "mal_id": info["mal_id"], "description": info["description"], "poster_url": info["poster_url"],
                "trailer_url": info["trailer_url"], "season": season, "studio": studio,
                "anime_type": info["anime_type"], "status": info["status"],
            }
            if anime:
                for key, value in fields.items():
                    setattr(anime, key, value)
                anime.save()
                updated += 1
            else:
                anime = Anime.objects.create(title=info["title"], **fields)
                created += 1
            anime.genres.set([Genre.objects.get_or_create(name=name)[0] for name in info["genres"]])
            for number in range(1, min(info["episodes"], options["episodes_cap"]) + 1):
                Episode.objects.get_or_create(anime=anime, number=number, defaults={"title": f"Эпизод {number}"})
        self.stdout.write(self.style.SUCCESS(f"Импорт: добавлено {created}, обновлено {updated}, пропущено {skipped}."))
