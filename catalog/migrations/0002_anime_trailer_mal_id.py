from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("catalog", "0001_initial")]

    operations = [
        migrations.AddField(
            model_name="anime",
            name="trailer_url",
            field=models.URLField(blank=True, help_text="Ссылка на трейлер YouTube (youtube.com/watch?v=... или youtu.be/...)", max_length=1000),
        ),
        migrations.AddField(
            model_name="anime",
            name="mal_id",
            field=models.PositiveIntegerField(blank=True, help_text="ID в MyAnimeList (заполняется при импорте)", null=True, unique=True),
        ),
    ]
