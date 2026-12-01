from django.shortcuts import render

# Create your views here.
from django.contrib import messages
from django.db import transaction
from django.shortcuts import redirect, render

from .forms import FormularzZgloszenia
from .models import Dzial, Przypisanie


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
                Przypisanie.objects.create(
                    zgloszenie=zgloszenie,
                    dzial=dzial_reklamacji,
                )
            messages.success(request, "Dziękujemy! Twoje zgłoszenie zostało przyjęte.")
            return redirect("dodaj_zgloszenie")
    else:
        formularz = FormularzZgloszenia()

    return render(request, "zgloszenia/formularz.html", {"formularz": formularz})