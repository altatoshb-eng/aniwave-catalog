from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("anime/", views.anime_list, name="anime_list"),
    path("anime/<slug:slug>/", views.anime_detail, name="anime_detail"),
    path("season/<int:year>/<slug:season_slug>/", views.season_page, name="season_page"),
    path("genre/<slug:slug>/", views.genre_page, name="genre_page"),
    path("my-list/", views.my_list, name="my_list"),
    path("watch/<int:pk>/", views.watch_episode, name="watch_episode"),
    path("watch/<int:pk>/progress/", views.save_progress, name="save_progress"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]
