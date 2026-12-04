import os
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Создаёт администратора, если заданы WEB_ADMIN_USERNAME и WEB_ADMIN_PASSWORD."

    def handle(self, *args, **options):
        username = os.environ.get("WEB_ADMIN_USERNAME", "").strip()
        password = os.environ.get("WEB_ADMIN_PASSWORD", "")
        email = os.environ.get("WEB_ADMIN_EMAIL", "").strip()
        if not username and not password:
            self.stdout.write("Переменные администратора не заданы — пропускаю.")
            return
        if not username or not password:
            raise CommandError("Нужно задать обе переменные WEB_ADMIN_USERNAME и WEB_ADMIN_PASSWORD.")
        User = get_user_model()
        user, created = User.objects.get_or_create(username=username, defaults={"email": email, "is_staff": True, "is_superuser": True})
        if not created and not user.is_superuser:
            raise CommandError("Такой пользователь уже существует и не является суперпользователем.")
        user.email = email or user.email
        user.is_staff = True
        user.is_superuser = True
        user.set_password(password)
        user.save()
        self.stdout.write(self.style.SUCCESS(f"Суперпользователь {username} создан/обновлён."))
