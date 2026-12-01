from django.contrib import admin

from .models import Dzial, ProfilPracownika, Przypisanie, Zgloszenie


admin.site.register(Dzial) # rejestruje model Dzial w panelu administracyjnym Django, umożliwiając jego zarządzanie przez interfejs admina.


class PrzypisanieInline(admin.TabularInline):
    model = Przypisanie
    fields = ("dzial", "status")
    extra = 0

    def has_view_permission(self, request, obj=None):
        if not request.user.is_active or not request.user.is_staff:
            return False
        if request.user.is_superuser:
            return True
        return ProfilPracownika.objects.filter(
            uzytkownik=request.user,
            rola__in=ProfilPracownika.Rola.values,
        ).exists()

    def get_queryset(self, request):
        przypisania = super().get_queryset(request)
        if request.user.is_superuser:
            return przypisania

        try:
            profil = request.user.profil_pracownika
        except ProfilPracownika.DoesNotExist:
            return przypisania.none()

        if profil.rola == ProfilPracownika.Rola.KOORDYNATOR:
            return przypisania
        if profil.rola == ProfilPracownika.Rola.PRACOWNIK:
            return przypisania.filter(dzial_id=profil.dzial_id)
        return przypisania.none()


@admin.register(Zgloszenie) # rejestruje model Zgloszenie w panelu administracyjnym Django, umożliwiając jego zarządzanie przez interfejs admina.
class ZgloszenieAdmin(admin.ModelAdmin): 
    inlines = [PrzypisanieInline]  # każdy dział ma osobny wiersz i status

    def has_view_permission(self, request, obj=None):
        if not request.user.is_active or not request.user.is_staff:
            return False
        if request.user.is_superuser:
            return True
        return ProfilPracownika.objects.filter(
            uzytkownik=request.user,
            rola__in=ProfilPracownika.Rola.values,
        ).exists()

    def has_module_permission(self, request):
        return self.has_view_permission(request)

    def get_queryset(self, request):
        zgloszenia = super().get_queryset(request)
        if request.user.is_superuser:
            return zgloszenia

        try:
            profil = request.user.profil_pracownika
        except ProfilPracownika.DoesNotExist:
            return zgloszenia.none()

        if profil.rola == ProfilPracownika.Rola.KOORDYNATOR:
            return zgloszenia
        if profil.rola == ProfilPracownika.Rola.PRACOWNIK:
            return zgloszenia.filter(przypisania__dzial_id=profil.dzial_id)
        return zgloszenia.none()


@admin.register(ProfilPracownika)
class ProfilPracownikaAdmin(admin.ModelAdmin):
    list_display = ("uzytkownik", "dzial", "rola")
    fields = ("uzytkownik", "dzial", "rola")
