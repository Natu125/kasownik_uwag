from django.conf import settings
from django.db import models


class Dzial(models.Model):
    nazwa = models.CharField("nazwa", max_length=100, unique=True)
    opis = models.TextField("zakres odpowiedzialności")

    class Meta:
        verbose_name = "dział"
        verbose_name_plural = "działy"

    def __str__(self):
        return self.nazwa 


class Zgloszenie(models.Model):
    email = models.EmailField("adres e-mail pasażera")
    tresc = models.TextField("treść zgłoszenia")
    utworzono = models.DateTimeField("data zgłoszenia", auto_now_add=True)
    wymaga_weryfikacji = models.BooleanField(
        "wymaga ręcznej weryfikacji",
        default=True,
    )
    dzialy = models.ManyToManyField(
        Dzial,
        through="Przypisanie",
        verbose_name="przypisane działy",
        related_name="zgloszenia",
        blank=True, # pozwoli przyjąć sprawę od pasażera, zanim backend wybierze dla niej działy
    )

    class Meta:
        verbose_name = "zgłoszenie"
        verbose_name_plural = "zgłoszenia"

    def __str__(self):   # okresla, jak obiekt będzie wyświetlany w panelu adm
        return f"Zgłoszenie nr {self.pk}"

class Przypisanie(models.Model):
    class Status(models.TextChoices):
        NOWE = "nowe", "Nowe"
        ODCZYTANE = "odczytane", "Odczytane"
        W_TRAKCIE = "w_trakcie", "W trakcie"
        ZAMKNIETE = "zamkniete", "Zamknięte"

    zgloszenie = models.ForeignKey(
        Zgloszenie,
        on_delete=models.CASCADE,
        related_name="przypisania",
        verbose_name="zgłoszenie",
    )
    dzial = models.ForeignKey(
        Dzial,
        on_delete=models.CASCADE,
        related_name="przypisania",
        verbose_name="dział",
    )
    status = models.CharField(
        "status działu",
        max_length=20,
        choices=Status.choices,
        default=Status.NOWE,
    )

    class Meta:
        verbose_name = "przypisanie działu"
        verbose_name_plural = "działy i ich statusy"
        # Zachowujemy istniejącą tabelę oraz dotychczasowe przypisania.
        db_table = "zgloszenia_zgloszenie_dzialy"
        unique_together = [("zgloszenie", "dzial")]

    def __str__(self):
        return f"{self.zgloszenie} — {self.dzial}: {self.get_status_display()}"

class ProfilPracownika(models.Model):
    class Rola(models.TextChoices):
        PRACOWNIK = "pracownik", "Pracownik działu"
        KOORDYNATOR = "koordynator", "Koordynator reklamacji"

    uzytkownik = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profil_pracownika",
        verbose_name="konto użytkownika",
    )
    dzial = models.ForeignKey(
        Dzial,
        on_delete=models.PROTECT,
        related_name="pracownicy",
        verbose_name="dział",
    )
    rola = models.CharField(
        "rola",
        max_length=20,
        choices=Rola.choices,
        default=Rola.PRACOWNIK,
    )

    class Meta:
        verbose_name = "profil pracownika"
        verbose_name_plural = "profile pracowników"

    def __str__(self):
        return f"{self.uzytkownik} — {self.dzial}"
