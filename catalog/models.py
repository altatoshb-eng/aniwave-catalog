import re

from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils.text import slugify

_RU_TRANSLATION = str.maketrans({
    "а":"a", "б":"b", "в":"v", "г":"g", "д":"d", "е":"e", "ё":"e", "ж":"zh", "з":"z", "и":"i", "й":"i",
    "к":"k", "л":"l", "м":"m", "н":"n", "о":"o", "п":"p", "р":"r", "с":"s", "т":"t", "у":"u", "ф":"f",
    "х":"kh", "ц":"ts", "ч":"ch", "ш":"sh", "щ":"shch", "ъ":"", "ы":"y", "ь":"", "э":"e", "ю":"yu", "я":"ya",
    "А":"a", "Б":"b", "В":"v", "Г":"g", "Д":"d", "Е":"e", "Ё":"e", "Ж":"zh", "З":"z", "И":"i", "Й":"i",
    "К":"k", "Л":"l", "М":"m", "Н":"n", "О":"o", "П":"p", "Р":"r", "С":"s", "Т":"t", "У":"u", "Ф":"f",
    "Х":"kh", "Ц":"ts", "Ч":"ch", "Ш":"sh", "Щ":"shch", "Ъ":"", "Ы":"y", "Ь":"", "Э":"e", "Ю":"yu", "Я":"ya",
})

def make_slug(value):
    return slugify(value.translate(_RU_TRANSLATION)) or "item"

_SEASON_SLUGS = {"Зима": "winter", "Весна": "spring", "Лето": "summer", "Осень": "autumn"}


class Season(models.Model):
    SEASONS = [
        ("Зима", "Зима"),
        ("Весна", "Весна"),
        ("Лето", "Лето"),
        ("Осень", "Осень"),
    ]
    name = models.CharField(max_length=10, choices=SEASONS)
    year = models.PositiveSmallIntegerField(validators=[MinValueValidator(1960)])

    class Meta:
        ordering = ["-year", "name"]
        constraints = [
            models.UniqueConstraint(fields=["year", "name"], name="unique_season_year_name"),
            models.CheckConstraint(condition=models.Q(year__gte=1960) & models.Q(name__in=["Зима", "Весна", "Лето", "Осень"]), name="season_valid_year_name"),
        ]
        verbose_name = "Сезон"
        verbose_name_plural = "Сезоны"

    def __str__(self):
        return f"{self.name} {self.year}"

    @property
    def url_slug(self):
        return _SEASON_SLUGS.get(self.name, "season")


class Studio(models.Model):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Студия"
        verbose_name_plural = "Студии"

    def save(self, *args, **kwargs):
        if not self.slug:
            base = make_slug(self.name)
            candidate = base
            counter = 2
            while Studio.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base}-{counter}"
                counter += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Genre(models.Model):
    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=80, unique=True, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Жанр"
        verbose_name_plural = "Жанры"

    def save(self, *args, **kwargs):
        if not self.slug:
            base = make_slug(self.name)
            candidate = base
            counter = 2
            while Genre.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base}-{counter}"
                counter += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Anime(models.Model):
    TYPES = [("TV", "ТВ"), ("Фильм", "Фильм"), ("OVA", "OVA"), ("ONA", "ONA")]
    STATUSES = [("Анонс", "Анонс"), ("Онгоинг", "Онгоинг"), ("Вышло", "Вышло")]

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    description = models.TextField(blank=True)
    poster_url = models.URLField(max_length=1000, blank=True, help_text="Ссылка на изображение, использование которого разрешено")
    trailer_url = models.URLField(max_length=1000, blank=True, help_text="Ссылка на трейлер YouTube (youtube.com/watch?v=... или youtu.be/...)")
    mal_id = models.PositiveIntegerField(null=True, blank=True, unique=True, help_text="ID в MyAnimeList (заполняется при импорте)")
    season = models.ForeignKey(Season, on_delete=models.PROTECT, related_name="anime")
    studio = models.ForeignKey(Studio, on_delete=models.SET_NULL, null=True, blank=True, related_name="anime")
    genres = models.ManyToManyField(Genre, through="AnimeGenre", related_name="anime")
    anime_type = models.CharField(max_length=10, choices=TYPES, default="TV")
    status = models.CharField(max_length=10, choices=STATUSES, default="Вышло")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "title"]
        indexes = [models.Index(fields=["season"], name="anime_season_idx")]
        verbose_name = "Аниме"
        verbose_name_plural = "Аниме"

    def save(self, *args, **kwargs):
        if not self.slug:
            base = make_slug(self.title)
            candidate = base
            counter = 2
            while Anime.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base}-{counter}"
                counter += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    @property
    def trailer_embed_url(self):
        """Ссылка для встраивания трейлера YouTube или пустая строка."""
        match = re.search(r"(?:youtube\.com/(?:watch\?(?:.*&)?v=|embed/|shorts/)|youtu\.be/)([\w-]{11})", self.trailer_url or "")
        if not match:
            return ""
        return f"https://www.youtube-nocookie.com/embed/{match.group(1)}"


class Episode(models.Model):
    anime = models.ForeignKey(Anime, on_delete=models.CASCADE, related_name="episodes")
    number = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    title = models.CharField(max_length=200, blank=True)
    air_date = models.DateField(null=True, blank=True)
    video_url = models.URLField(max_length=1000, blank=True, help_text="Только разрешённая ссылка на видео")

    class Meta:
        ordering = ["number"]
        constraints = [models.UniqueConstraint(fields=["anime", "number"], name="unique_episode_per_anime")]
        verbose_name = "Серия"
        verbose_name_plural = "Серии"

    def __str__(self):
        return f"{self.anime.title} — серия {self.number}"


class AnimeGenre(models.Model):
    anime = models.ForeignKey(Anime, on_delete=models.CASCADE)
    genre = models.ForeignKey(Genre, on_delete=models.CASCADE)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["anime", "genre"], name="unique_anime_genre")]
        indexes = [models.Index(fields=["genre"], name="animegenre_genre_idx")]
        verbose_name = "Жанр аниме"
        verbose_name_plural = "Жанры аниме"


class ListEntry(models.Model):
    STATUSES = [
        ("watching", "Смотрю"),
        ("planned", "В планах"),
        ("completed", "Просмотрено"),
        ("dropped", "Брошено"),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="anime_list")
    anime = models.ForeignKey(Anime, on_delete=models.CASCADE, related_name="list_entries")
    list_status = models.CharField(max_length=12, choices=STATUSES, default="planned")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "anime"], name="unique_user_anime_list_entry")]
        ordering = ["-updated_at"]
        verbose_name = "Запись личного списка"
        verbose_name_plural = "Личные списки"

    def __str__(self):
        return f"{self.user} — {self.anime} ({self.get_list_status_display()})"


class Review(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="anime_reviews")
    anime = models.ForeignKey(Anime, on_delete=models.CASCADE, related_name="reviews")
    score = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(10)])
    text = models.TextField(max_length=3000, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "anime"], name="unique_user_anime_review"),
            models.CheckConstraint(condition=models.Q(score__gte=1) & models.Q(score__lte=10), name="review_score_1_10"),
        ]
        ordering = ["-updated_at"]
        indexes = [models.Index(fields=["anime"], name="review_anime_idx")]
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"

    def __str__(self):
        return f"{self.user} — {self.anime}: {self.score}/10"


class WatchProgress(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="watch_progress")
    episode = models.ForeignKey(Episode, on_delete=models.CASCADE, related_name="progress_records")
    position_sec = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0)])
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "episode"], name="unique_user_episode_progress"),
            models.CheckConstraint(condition=models.Q(position_sec__gte=0), name="watch_position_nonnegative"),
        ]
        ordering = ["-updated_at"]
        verbose_name = "Прогресс просмотра"
        verbose_name_plural = "Прогресс просмотра"

    def __str__(self):
        return f"{self.user} — {self.episode} ({self.position_sec} сек.)"
