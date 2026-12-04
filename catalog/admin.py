from django.contrib import admin
from .models import Anime, AnimeGenre, Episode, Genre, ListEntry, Review, Season, Studio, WatchProgress


class EpisodeInline(admin.TabularInline):
    model = Episode
    extra = 1


class AnimeGenreInline(admin.TabularInline):
    model = AnimeGenre
    extra = 1


@admin.register(Anime)
class AnimeAdmin(admin.ModelAdmin):
    list_display = ("title", "season", "studio", "anime_type", "status")
    list_filter = ("season__year", "season__name", "anime_type", "status", "genres")
    search_fields = ("title", "description", "studio__name")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [AnimeGenreInline, EpisodeInline]


@admin.register(Season)
class SeasonAdmin(admin.ModelAdmin):
    list_display = ("name", "year")
    list_filter = ("year", "name")


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Studio)
class StudioAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}

admin.site.register(ListEntry)
admin.site.register(Review)
admin.site.register(WatchProgress)
