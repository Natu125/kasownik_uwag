from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("zgloszenia", "0001_initial"),
    ]

    operations = [
        # Tabela połączeń już istnieje. Nadajemy jej model bez kasowania danych.
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.CreateModel(
                    name="Przypisanie",
                    fields=[
                        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                        ("zgloszenie", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="przypisania", to="zgloszenia.zgloszenie", verbose_name="zgłoszenie")),
                        ("dzial", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="przypisania", to="zgloszenia.dzial", verbose_name="dział")),
                    ],
                    options={
                        "verbose_name": "przypisanie działu",
                        "verbose_name_plural": "działy i ich statusy",
                        "db_table": "zgloszenia_zgloszenie_dzialy",
                        "unique_together": {("zgloszenie", "dzial")},
                    },
                ),
                migrations.AlterField(
                    model_name="zgloszenie",
                    name="dzialy",
                    field=models.ManyToManyField(blank=True, related_name="zgloszenia", through="zgloszenia.Przypisanie", to="zgloszenia.dzial", verbose_name="przypisane działy"),
                ),
            ],
        ),
        # Każde dotychczasowe przypisanie otrzymuje własny status początkowy.
        migrations.AddField(
            model_name="przypisanie",
            name="status",
            field=models.CharField(choices=[("nowe", "Nowe"), ("odczytane", "Odczytane"), ("w_trakcie", "W trakcie"), ("zamkniete", "Zamknięte")], default="nowe", max_length=20, verbose_name="status działu"),
        ),
    ]
