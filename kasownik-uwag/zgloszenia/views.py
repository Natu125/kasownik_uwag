from django.shortcuts import render

# Create your views here.
from django.contrib import admin, messages
from django.db import transaction
from django.shortcuts import redirect, render

from .forms import FormularzZgloszenia
from .klasyfikacja import przypisz_dzialy_z_ai
from .models import Dzial, ProfilPracownika, Przypisanie


def dodaj_zgloszenie(request):
    if request.method == "POST":
        formularz = FormularzZgloszenia(request.POST)
        if formularz.is_valid():
            with transaction.atomic():
                zgloszenie = formularz.save()
                dzial_reklamacji, _ = Dzial.objects.get_or_create(
                    nazwa="Dział Reklamacji",
                    defaults={"opis": "Ręczna weryfikacja zgłoszeń pasażerów."},
                )
                przypisanie_reklamacji = Przypisanie.objects.create(
                    zgloszenie=zgloszenie,
                    dzial=dzial_reklamacji,
                )
            przypisz_dzialy_z_ai(zgloszenie, przypisanie_reklamacji)
            messages.success(request, "Dziękujemy! Twoje zgłoszenie zostało przyjęte.")
            return redirect("dodaj_zgloszenie")
    else:
        formularz = FormularzZgloszenia()

    return render(request, "zgloszenia/formularz.html", {"formularz": formularz})

def wejscie_do_panelu(request):
    """Pracownik otwiera od razu zgłoszenia, administrator swój standardowy panel."""
    if not request.user.is_superuser and ProfilPracownika.objects.filter(uzytkownik=request.user).exists():
        return redirect("admin:zgloszenia_zgloszenie_changelist")
    return admin.site.index(request)
