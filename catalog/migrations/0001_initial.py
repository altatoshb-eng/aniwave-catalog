import django.core.validators
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]

    operations = [
        migrations.CreateModel(
            name="Genre",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=60, unique=True)),
                ("slug", models.SlugField(blank=True, max_length=80, unique=True)),
            ],
            options={"verbose_name": "Жанр", "verbose_name_plural": "Жанры", "ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="Season",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(choices=[("Зима", "Зима"), ("Весна", "Весна"), ("Лето", "Лето"), ("Осень", "Осень")], max_length=10)),
                ("year", models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(1960)])),
            ],
            options={"verbose_name": "Сезон", "verbose_name_plural": "Сезоны", "ordering": ["-year", "name"]},
        ),
        migrations.CreateModel(
            name="Studio",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120, unique=True)),
                ("slug", models.SlugField(blank=True, max_length=140, unique=True)),
            ],
            options={"verbose_name": "Студия", "verbose_name_plural": "Студии", "ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="Anime",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=200)),
                ("slug", models.SlugField(blank=True, max_length=220, unique=True)),
                ("description", models.TextField(blank=True)),
                ("poster_url", models.URLField(blank=True, help_text="Ссылка на изображение, использование которого разрешено", max_length=1000)),
                ("anime_type", models.CharField(choices=[("TV", "ТВ"), ("Фильм", "Фильм"), ("OVA", "OVA"), ("ONA", "ONA")], default="TV", max_length=10)),
                ("status", models.CharField(choices=[("Анонс", "Анонс"), ("Онгоинг", "Онгоинг"), ("Вышло", "Вышло")], default="Вышло", max_length=10)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("season", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="anime", to="catalog.season")),
                ("studio", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="anime", to="catalog.studio")),
            ],
            options={"verbose_name": "Аниме", "verbose_name_plural": "Аниме", "ordering": ["-created_at", "title"]},
        ),
        migrations.CreateModel(
            name="Episode",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("number", models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(1)])),
                ("title", models.CharField(blank=True, max_length=200)),
                ("air_date", models.DateField(blank=True, null=True)),
                ("video_url", models.URLField(blank=True, help_text="Только разрешённая ссылка на видео", max_length=1000)),
                ("anime", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="episodes", to="catalog.anime")),
            ],
            options={"verbose_name": "Серия", "verbose_name_plural": "Серии", "ordering": ["number"]},
        ),
        migrations.CreateModel(
            name="AnimeGenre",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("anime", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="catalog.anime")),
                ("genre", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="catalog.genre")),
            ],
            options={"verbose_name": "Жанр аниме", "verbose_name_plural": "Жанры аниме"},
        ),
        migrations.AddField(
            model_name="anime",
            name="genres",
            field=models.ManyToManyField(related_name="anime", through="catalog.AnimeGenre", to="catalog.genre"),
        ),
        migrations.CreateModel(
            name="ListEntry",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("list_status", models.CharField(choices=[("watching", "Смотрю"), ("planned", "В планах"), ("completed", "Просмотрено"), ("dropped", "Брошено")], default="planned", max_length=12)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("anime", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="list_entries", to="catalog.anime")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="anime_list", to=settings.AUTH_USER_MODEL)),
            ],
            options={"verbose_name": "Запись личного списка", "verbose_name_plural": "Личные списки", "ordering": ["-updated_at"]},
        ),
        migrations.CreateModel(
            name="Review",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("score", models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(10)])),
                ("text", models.TextField(blank=True, max_length=3000)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("anime", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="reviews", to="catalog.anime")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="anime_reviews", to=settings.AUTH_USER_MODEL)),
            ],
            options={"verbose_name": "Отзыв", "verbose_name_plural": "Отзывы", "ordering": ["-updated_at"]},
        ),
        migrations.CreateModel(
            name="WatchProgress",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("position_sec", models.PositiveIntegerField(default=0, validators=[django.core.validators.MinValueValidator(0)])),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("episode", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="progress_records", to="catalog.episode")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="watch_progress", to=settings.AUTH_USER_MODEL)),
            ],
            options={"verbose_name": "Прогресс просмотра", "verbose_name_plural": "Прогресс просмотра", "ordering": ["-updated_at"]},
        ),
        migrations.AddConstraint(model_name="season", constraint=models.UniqueConstraint(fields=("year", "name"), name="unique_season_year_name")),
        migrations.AddConstraint(model_name="season", constraint=models.CheckConstraint(condition=models.Q(("year__gte", 1960), ("name__in", ["Зима", "Весна", "Лето", "Осень"])), name="season_valid_year_name")),
        migrations.AddIndex(model_name="anime", index=models.Index(fields=["season"], name="anime_season_idx")),
        migrations.AddConstraint(model_name="episode", constraint=models.UniqueConstraint(fields=("anime", "number"), name="unique_episode_per_anime")),
        migrations.AddConstraint(model_name="animegenre", constraint=models.UniqueConstraint(fields=("anime", "genre"), name="unique_anime_genre")),
        migrations.AddIndex(model_name="animegenre", index=models.Index(fields=["genre"], name="animegenre_genre_idx")),
        migrations.AddConstraint(model_name="listentry", constraint=models.UniqueConstraint(fields=("user", "anime"), name="unique_user_anime_list_entry")),
        migrations.AddConstraint(model_name="review", constraint=models.UniqueConstraint(fields=("user", "anime"), name="unique_user_anime_review")),
        migrations.AddConstraint(model_name="review", constraint=models.CheckConstraint(condition=models.Q(("score__gte", 1), ("score__lte", 10)), name="review_score_1_10")),
        migrations.AddIndex(model_name="review", index=models.Index(fields=["anime"], name="review_anime_idx")),
        migrations.AddConstraint(model_name="watchprogress", constraint=models.UniqueConstraint(fields=("user", "episode"), name="unique_user_episode_progress")),
        migrations.AddConstraint(model_name="watchprogress", constraint=models.CheckConstraint(condition=models.Q(("position_sec__gte", 0)), name="watch_position_nonnegative")),
    ]
