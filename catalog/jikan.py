"""Работа с открытым API Jikan (данные MyAnimeList). Без зависимостей от Django."""
import json
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.jikan.moe/v4"

TYPE_MAP = {"TV": "TV", "Movie": "Фильм", "OVA": "OVA", "ONA": "ONA", "Special": "OVA", "TV Special": "OVA"}
STATUS_MAP = {"Finished Airing": "Вышло", "Currently Airing": "Онгоинг", "Not yet aired": "Анонс"}
SEASON_MAP = {"winter": "Зима", "spring": "Весна", "summer": "Лето", "fall": "Осень", "autumn": "Осень"}
GENRE_MAP = {
    "Action": "Экшен", "Adventure": "Приключения", "Comedy": "Комедия", "Drama": "Драма",
    "Fantasy": "Фэнтези", "Sci-Fi": "Фантастика", "Romance": "Романтика", "Horror": "Ужасы",
    "Mystery": "Детектив", "Slice of Life": "Повседневность", "Sports": "Спорт",
    "Supernatural": "Сверхъестественное", "Suspense": "Триллер", "Award Winning": "Награждённое",
    "Avant Garde": "Авангард", "Gourmet": "Кулинария", "Ecchi": "Этти",
}


def fetch(path, params=None, retries=3, pause=1.0):
    """GET-запрос к Jikan. Возвращает dict или None при ошибке. Соблюдает лимиты (пауза и повтор при 429)."""
    url = f"{API}{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={"User-Agent": "aniwave-catalog/1.0"})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                data = json.loads(response.read().decode("utf-8"))
            time.sleep(pause)
            return data
        except urllib.error.HTTPError as error:
            if error.code == 429:
                time.sleep(2 * (attempt + 1))
                continue
            return None
        except (urllib.error.URLError, TimeoutError, ValueError):
            time.sleep(1)
    return None


def season_from_item(item):
    """Возвращает (название_сезона_по-русски, год) или None."""
    year = item.get("year")
    season = SEASON_MAP.get((item.get("season") or "").lower())
    if season and year:
        return season, year
    start = ((item.get("aired") or {}).get("prop") or {}).get("from") or {}
    month, year = start.get("month"), start.get("year")
    if not (month and year):
        return None
    if month in (12, 1, 2):
        return "Зима", year
    if month in (3, 4, 5):
        return "Весна", year
    if month in (6, 7, 8):
        return "Лето", year
    return "Осень", year


def parse_item(item):
    """Превращает запись Jikan в словарь для модели. Возвращает None, если запись не подходит."""
    mal_id = item.get("mal_id")
    title = (item.get("title_english") or item.get("title") or "").strip()
    anime_type = TYPE_MAP.get(item.get("type") or "")
    rating = item.get("rating") or ""
    if not (mal_id and title and anime_type) or rating.startswith("Rx"):
        return None
    season = season_from_item(item)
    if not season or season[1] < 1960:
        return None
    images = (item.get("images") or {}).get("jpg") or {}
    youtube_id = (item.get("trailer") or {}).get("youtube_id")
    studios = item.get("studios") or []
    genres = []
    for genre in item.get("genres") or []:
        name = GENRE_MAP.get(genre.get("name"), genre.get("name"))
        if name:
            genres.append(name[:60])
    return {
        "mal_id": mal_id,
        "title": title[:200],
        "description": (item.get("synopsis") or "").replace("[Written by MAL Rewrite]", "").strip(),
        "poster_url": images.get("large_image_url") or images.get("image_url") or "",
        "trailer_url": f"https://www.youtube.com/watch?v={youtube_id}" if youtube_id else "",
        "season": season,
        "studio": (studios[0].get("name") or "")[:120] if studios else "",
        "anime_type": anime_type,
        "status": STATUS_MAP.get(item.get("status") or "", "Вышло"),
        "genres": genres,
        "episodes": item.get("episodes") or 0,
    }
