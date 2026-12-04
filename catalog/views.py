import json
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Q
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import RegisterForm, ReviewForm
from .models import Anime, Episode, Genre, ListEntry, Review, Season, WatchProgress


def home(request):
    base = Anime.objects.select_related("season", "studio").prefetch_related("genres")
    featured = base.annotate(avg_rating=Avg("reviews__score"), review_count=Count("reviews")).order_by("-avg_rating", "-created_at")[:8]
    latest = base.annotate(avg_rating=Avg("reviews__score")).order_by("-created_at")[:8]
    seasons = Season.objects.all()[:8]
    genres = Genre.objects.all()[:12]
    continue_item = None
    if request.user.is_authenticated:
        continue_item = WatchProgress.objects.filter(user=request.user).select_related("episode__anime").first()
    return render(request, "catalog/home.html", {
        "featured": featured, "latest": latest, "seasons": seasons,
        "genres": genres, "continue_item": continue_item,
    })


def anime_list(request):
    items = Anime.objects.select_related("season", "studio").prefetch_related("genres").annotate(avg_rating=Avg("reviews__score"), review_count=Count("reviews"))
    q = request.GET.get("q", "").strip()
    genre = request.GET.get("genre", "").strip()
    year = request.GET.get("year", "").strip()
    season_name = request.GET.get("season", "").strip()
    anime_type = request.GET.get("type", "").strip()
    if q:
        items = items.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(studio__name__icontains=q))
    if genre:
        items = items.filter(genres__slug=genre)
    if year.isdigit():
        items = items.filter(season__year=int(year))
    if season_name:
        items = items.filter(season__name=season_name)
    if anime_type:
        items = items.filter(anime_type=anime_type)
    return render(request, "catalog/anime_list.html", {
        "anime_list": items.distinct(), "genres": Genre.objects.all(), "seasons": Season.objects.all(),
        "q": q, "selected_genre": genre, "selected_year": year,
        "selected_season": season_name, "selected_type": anime_type,
    })


def anime_detail(request, slug):
    anime = get_object_or_404(
        Anime.objects.select_related("season", "studio").prefetch_related("genres", "episodes"), slug=slug
    )
    user_entry = None
    user_review = None
    if request.user.is_authenticated:
        user_entry = ListEntry.objects.filter(user=request.user, anime=anime).first()
        user_review = Review.objects.filter(user=request.user, anime=anime).first()

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.info(request, "Войдите в аккаунт, чтобы сохранить список или отзыв.")
            return redirect("login")
        action = request.POST.get("action")
        if action == "list":
            status = request.POST.get("list_status")
            allowed = {choice[0] for choice in ListEntry.STATUSES}
            if status not in allowed:
                messages.error(request, "Выберите корректный статус списка.")
            else:
                ListEntry.objects.update_or_create(user=request.user, anime=anime, defaults={"list_status": status})
                messages.success(request, "Личный список обновлён.")
            return redirect("anime_detail", slug=anime.slug)
        if action == "review":
            form = ReviewForm(request.POST)
            if form.is_valid():
                Review.objects.update_or_create(
                    user=request.user, anime=anime,
                    defaults={"score": form.cleaned_data["score"], "text": form.cleaned_data["text"]},
                )
                messages.success(request, "Отзыв сохранён.")
                return redirect("anime_detail", slug=anime.slug)
        else:
            form = ReviewForm()
    else:
        form = ReviewForm(instance=user_review)

    reviews = anime.reviews.select_related("user")
    rating = reviews.aggregate(value=Avg("score"))["value"]
    progress = None
    if request.user.is_authenticated:
        progress = WatchProgress.objects.filter(user=request.user, episode__anime=anime).select_related("episode").order_by("-updated_at").first()
    return render(request, "catalog/detail.html", {
        "anime": anime, "user_entry": user_entry, "list_statuses": ListEntry.STATUSES, "user_review": user_review, "review_form": form,
        "reviews": reviews, "rating": rating, "review_count": reviews.count(), "progress": progress,
    })


def season_page(request, year, season_slug):
    season_names = {"winter": "Зима", "spring": "Весна", "summer": "Лето", "autumn": "Осень"}
    season_name = season_names.get(season_slug)
    if not season_name:
        from django.http import Http404
        raise Http404("Сезон не найден")
    season = get_object_or_404(Season, year=year, name=season_name)
    genre_slug = request.GET.get("genre", "")
    items = Anime.objects.filter(season=season).select_related("studio", "season").prefetch_related("genres").annotate(avg_rating=Avg("reviews__score"), review_count=Count("reviews"))
    if genre_slug:
        items = items.filter(genres__slug=genre_slug)
    return render(request, "catalog/season.html", {
        "season": season, "anime_list": items.distinct(), "genres": Genre.objects.all(), "selected_genre": genre_slug,
    })


def genre_page(request, slug):
    genre = get_object_or_404(Genre, slug=slug)
    items = genre.anime.select_related("season", "studio").prefetch_related("genres").annotate(avg_rating=Avg("reviews__score"), review_count=Count("reviews"))
    return render(request, "catalog/genre.html", {"genre": genre, "anime_list": items})


@login_required
def my_list(request):
    selected = request.GET.get("status", "")
    entries = ListEntry.objects.filter(user=request.user).select_related("anime", "anime__season", "anime__studio").prefetch_related("anime__genres")
    if selected in {choice[0] for choice in ListEntry.STATUSES}:
        entries = entries.filter(list_status=selected)
    return render(request, "catalog/my_list.html", {"entries": entries, "selected_status": selected, "statuses": ListEntry.STATUSES})


@login_required
def watch_episode(request, pk):
    episode = get_object_or_404(Episode.objects.select_related("anime"), pk=pk)
    progress, _ = WatchProgress.objects.get_or_create(user=request.user, episode=episode)
    episodes = list(episode.anime.episodes.all())
    index = next((i for i, item in enumerate(episodes) if item.pk == episode.pk), 0)
    previous_episode = episodes[index - 1] if index > 0 else None
    next_episode = episodes[index + 1] if index + 1 < len(episodes) else None
    return render(request, "catalog/watch.html", {
        "episode": episode, "progress": progress,
        "previous_episode": previous_episode, "next_episode": next_episode,
    })


@login_required
@require_POST
def save_progress(request, pk):
    episode = get_object_or_404(Episode, pk=pk)
    try:
        payload = json.loads(request.body.decode("utf-8"))
        position = int(payload.get("position_sec", 0))
    except (ValueError, TypeError, json.JSONDecodeError):
        return HttpResponseBadRequest("Некорректное значение позиции")
    position = max(0, min(position, 24 * 60 * 60))
    WatchProgress.objects.update_or_create(
        user=request.user, episode=episode,
        defaults={"position_sec": position},
    )
    return JsonResponse({"saved": True, "position_sec": position})


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Аккаунт создан. Добро пожаловать!")
        return redirect("home")
    return render(request, "registration/register.html", {"form": form})
