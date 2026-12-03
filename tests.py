from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Anime, Episode, Genre, ListEntry, Review, Season, Studio, WatchProgress


class CatalogPagesTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="viewer", password="TestPass_12345")
        self.season = Season.objects.create(name="Лето", year=2025)
        self.studio = Studio.objects.create(name="Test Studio")
        self.genre = Genre.objects.create(name="Комедия")
        self.anime = Anime.objects.create(
            title="Тестовое приключение",
            description="Демонстрационное описание.",
            season=self.season,
            studio=self.studio,
        )
        self.anime.genres.add(self.genre)
        self.episode = Episode.objects.create(anime=self.anime, number=1, title="Начало")

    def test_home_loads(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)

    def test_anime_detail_loads_by_slug(self):
        response = self.client.get(reverse("anime_detail", args=[self.anime.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.anime.title)

    def test_season_page_and_genre_filter(self):
        response = self.client.get(reverse("season_page", args=[2025, "summer"]), {"genre": self.genre.slug})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.anime.title)

    def test_list_requires_login(self):
        response = self.client.get(reverse("my_list"))
        self.assertEqual(response.status_code, 302)

    def test_user_can_save_progress(self):
        self.client.login(username="viewer", password="TestPass_12345")
        response = self.client.post(
            reverse("save_progress", args=[self.episode.pk]),
            data='{"position_sec": 75}',
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        progress = WatchProgress.objects.get(user=self.user, episode=self.episode)
        self.assertEqual(progress.position_sec, 75)

    def test_user_can_add_anime_to_list(self):
        self.client.login(username="viewer", password="TestPass_12345")
        response = self.client.post(
            reverse("anime_detail", args=[self.anime.slug]),
            {"action": "list", "list_status": "watching"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(ListEntry.objects.get(user=self.user, anime=self.anime).list_status, "watching")
