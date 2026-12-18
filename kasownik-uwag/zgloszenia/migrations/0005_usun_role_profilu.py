from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("zgloszenia", "0004_profil_pracownika"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="profilpracownika",
            name="rola",
        ),
    ]
