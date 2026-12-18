from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.db.models import Count, F
from django.utils.html import format_html

from .forms import FormularzPrzypisaniaReklamacji
from .models import Dzial, ProfilPracownika, Przypisanie, Zgloszenie


admin.site.register(Dzial) # rejestruje model Dzial w panelu administracyjnym Django, umożliwiając jego zarządzanie przez interfejs admina.


def czy_reklamacje(request):
    if not request.user.is_active or not request.user.is_staff or request.user.is_superuser:
        return False
    try:
        return request.user.profil_pracownika.dzial.nazwa == "Dział Reklamacji"
    except ProfilPracownika.DoesNotExist:
        return False


class StatusDzialuFilter(admin.SimpleListFilter):
    title = "status w moim dziale"
    parameter_name = "status_dzialu"

    def lookups(self, request, model_admin):
        return Przypisanie.Status.choices

    def queryset(self, request, queryset):
        if self.value() in Przypisanie.Status.values:
            return queryset.filter(status_mojego_dzialu=self.value())
        return queryset


class PrzypisanieInline(admin.TabularInline):
    model = Przypisanie
    fields = ("dzial", "status")
    extra = 0

    def has_add_permission(self, request, obj=None):
        return czy_reklamacje(request) or super().has_add_permission(request, obj)

    def has_change_permission(self, request, obj=None):
        return czy_reklamacje(request) or super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        return czy_reklamacje(request) or super().has_delete_permission(request, obj)

    def get_readonly_fields(self, request, obj=None):
        if czy_reklamacje(request):
            return ("status",)
        return super().get_readonly_fields(request, obj)

    def get_formset(self, request, obj=None, **kwargs):
        if czy_reklamacje(request):
            kwargs["form"] = FormularzPrzypisaniaReklamacji
            kwargs["min_num"] = 1
            kwargs["validate_min"] = True
        return super().get_formset(request, obj, **kwargs)

    def has_view_permission(self, request, obj=None):
        if not request.user.is_active or not request.user.is_staff:
            return False
        if request.user.is_superuser:
            return True
        return ProfilPracownika.objects.filter(
            uzytkownik=request.user,
        ).exists()

    def get_queryset(self, request):
        przypisania = super().get_queryset(request)
        if request.user.is_superuser:
            return przypisania

        try:
            profil = request.user.profil_pracownika
        except ProfilPracownika.DoesNotExist:
            return przypisania.none()

        if czy_reklamacje(request):
            return przypisania
        return przypisania.filter(dzial_id=profil.dzial_id)


@admin.register(Zgloszenie) # rejestruje model Zgloszenie w panelu administracyjnym Django, umożliwiając jego zarządzanie przez interfejs admina.
class ZgloszenieAdmin(admin.ModelAdmin): 
    inlines = [PrzypisanieInline]  # każdy dział ma osobny wiersz i status
    list_display = ("podglad_zgloszenia",)
    actions = ["rozpocznij_obsluge", "zakoncz_obsluge"]

    def kontekst_panelu(self, request):
        if request.user.is_superuser or not self.has_view_permission(request):
            return {}
        return {"dzial_pracownika": request.user.profil_pracownika.dzial,
                "panel_reklamacji": czy_reklamacje(request)}

    def changelist_view(self, request, extra_context=None):
        kontekst = self.kontekst_panelu(request)
        if kontekst:
            kontekst["zakladki"] = self.zakladki_panelu(request)
        odpowiedz = super().changelist_view(request, {**(extra_context or {}), **kontekst})
        if kontekst and hasattr(odpowiedz, "template_name"):
            odpowiedz.template_name = "zgloszenia/panel/lista.html"
        return odpowiedz

    def get_search_fields(self, request):
        if request.user.is_superuser:
            return super().get_search_fields(request)
        return ("tresc", "email")

    def zakladki_panelu(self, request):
        zgloszenia, _ = self.get_search_results(request, self.get_queryset(request), request.GET.get("q", ""))
        if czy_reklamacje(request):
            parametr = "wymaga_weryfikacji__exact"
            pole = "wymaga_weryfikacji"
            opcje = [("1", "Do weryfikacji", True), ("0", "Bez weryfikacji", False)]
        else:
            parametr = "status_dzialu"
            pole = "status_mojego_dzialu"
            opcje = [(wartosc, nazwa, wartosc) for wartosc, nazwa in Przypisanie.Status.choices]
        liczby = dict(zgloszenia.order_by().values_list(pole).annotate(liczba=Count("pk")))
        wybrane = request.GET.get(parametr, "")
        zakladki = []
        for wartosc, nazwa, klucz in [("", "Wszystkie", None)] + opcje:
            parametry = request.GET.copy()
            parametry.pop("p", None)
            parametry.pop(parametr, None)
            if wartosc:
                parametry[parametr] = wartosc
            zakladki.append({"nazwa": nazwa, "liczba": sum(liczby.values()) if klucz is None else liczby.get(klucz, 0),
                             "url": "?" + parametry.urlencode(), "aktywna": wartosc == wybrane})
        return zakladki

    def render_change_form(self, request, context, add=False, change=False, form_url="", obj=None):
        kontekst = self.kontekst_panelu(request)
        context.update(kontekst)
        odpowiedz = super().render_change_form(request, context, add, change, form_url, obj)
        if kontekst:
            odpowiedz.template_name = "zgloszenia/panel/szczegoly.html"
        return odpowiedz

    def get_list_display(self, request):
        if request.user.is_superuser:
            return super().get_list_display(request)
        pola = ("podglad_zgloszenia", "skrot_tresci", "utworzono")
        if czy_reklamacje(request):
            return pola + ("przydzielone_dzialy", "do_weryfikacji")
        return pola + ("status_dzialu",)

    def get_fieldsets(self, request, obj=None):
        if request.user.is_superuser:
            return super().get_fieldsets(request, obj)
        sekcje = [("Zgłoszenie pasażera", {"fields": ("email", "tresc")})]
        if czy_reklamacje(request):
            sekcje.append(("Ręczna weryfikacja", {"fields": ("wymaga_weryfikacji",)}))
        return sekcje

    @admin.display(description="Treść")
    def skrot_tresci(self, obj):
        tekst = " ".join(obj.tresc.split())
        return tekst if len(tekst) <= 100 else tekst[:97] + "…"

    @admin.display(description="Status w moim dziale")
    def status_dzialu(self, obj):
        status = getattr(obj, "status_mojego_dzialu", None)
        nazwa = dict(Przypisanie.Status.choices).get(status, "—")
        return format_html('<span class="status status-{}">{}</span>', status or "brak", nazwa)

    @admin.display(description="Przydzielone działy")
    def przydzielone_dzialy(self, obj):
        return ", ".join(dzial.nazwa for dzial in obj.dzialy.all()) or "Brak przydziału"

    @admin.display(description="Ręczna weryfikacja", ordering="wymaga_weryfikacji")
    def do_weryfikacji(self, obj):
        return format_html('<span class="status status-{}">{}</span>',
                           "nowe" if obj.wymaga_weryfikacji else "odczytane",
                           "Do sprawdzenia" if obj.wymaga_weryfikacji else "Nie wymaga")

    def get_list_filter(self, request):
        if request.user.is_superuser or czy_reklamacje(request):
            return ("wymaga_weryfikacji",)
        return (StatusDzialuFilter,)

    def has_change_permission(self, request, obj=None):
        return czy_reklamacje(request) or super().has_change_permission(request, obj)

    def has_add_permission(self, request):
        if czy_reklamacje(request):
            return False
        return super().has_add_permission(request)

    def has_delete_permission(self, request, obj=None):
        if czy_reklamacje(request):
            return False
        return super().has_delete_permission(request, obj)

    def get_readonly_fields(self, request, obj=None):
        if czy_reklamacje(request):
            return ("email", "tresc")
        return super().get_readonly_fields(request, obj)

    def has_obsluga_permission(self, request):
        return (
            request.user.is_active
            and request.user.is_staff
            and ProfilPracownika.objects.filter(
                uzytkownik=request.user,
            ).exclude(dzial__nazwa="Dział Reklamacji").exists()
        )

    @admin.action(
        description="Rozpocznij obsługę w moim dziale",
        permissions=["obsluga"],
    )
    def rozpocznij_obsluge(self, request, queryset):
        if not self.has_obsluga_permission(request):
            raise PermissionDenied

        profil = request.user.profil_pracownika
        zmieniono = Przypisanie.objects.filter(
            zgloszenie__in=queryset,
            dzial_id=profil.dzial_id,
            status=Przypisanie.Status.ODCZYTANE,
        ).update(status=Przypisanie.Status.W_TRAKCIE)
        self.message_user(
            request,
            f"Rozpoczęto obsługę w Twoim dziale: {zmieniono}. "
            "Zmieniono tylko przypisania ze statusem Odczytane.",
        )

    @admin.action(
        description="Zakończ obsługę w moim dziale",
        permissions=["obsluga"],
    )
    def zakoncz_obsluge(self, request, queryset):
        if not self.has_obsluga_permission(request):
            raise PermissionDenied

        profil = request.user.profil_pracownika
        zmieniono = Przypisanie.objects.filter(
            zgloszenie__in=queryset,
            dzial_id=profil.dzial_id,
            status=Przypisanie.Status.W_TRAKCIE,
        ).update(status=Przypisanie.Status.ZAMKNIETE)
        self.message_user(
            request,
            f"Zakończono obsługę w Twoim dziale: {zmieniono}. "
            "Zmieniono tylko przypisania ze statusem W trakcie.",
        )

    @admin.display(description="Zgłoszenie")
    def podglad_zgloszenia(self, obj):
        nowe = getattr(obj, "status_mojego_dzialu", None) == Przypisanie.Status.NOWE
        return format_html(
            '<span style="font-weight: {};">{}</span>',
            "bold" if nowe else "normal",
            str(obj),
        )

    def change_view(self, request, object_id, form_url="", extra_context=None):
        odpowiedz = super().change_view(request, object_id, form_url, extra_context)
        if (
            request.method != "GET"
            or odpowiedz.status_code != 200
            or request.user.is_superuser
            or not self.has_view_permission(request)
        ):
            return odpowiedz

        profil = ProfilPracownika.objects.filter(
            uzytkownik=request.user,
        ).exclude(dzial__nazwa="Dział Reklamacji").first()
        if profil is not None:
            zmieniono = Przypisanie.objects.filter(
                zgloszenie=odpowiedz.context_data["original"],
                dzial_id=profil.dzial_id,
                status=Przypisanie.Status.NOWE,
            ).update(status=Przypisanie.Status.ODCZYTANE)
            if zmieniono:
                return super().change_view(request, object_id, form_url, extra_context)
        return odpowiedz

    def has_view_permission(self, request, obj=None):
        if not request.user.is_active or not request.user.is_staff:
            return False
        if request.user.is_superuser:
            return True
        return ProfilPracownika.objects.filter(
            uzytkownik=request.user,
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

        if czy_reklamacje(request):
            return zgloszenia.prefetch_related("dzialy")
        return zgloszenia.filter(przypisania__dzial_id=profil.dzial_id).annotate(
            status_mojego_dzialu=F("przypisania__status"),
        )


@admin.register(ProfilPracownika)
class ProfilPracownikaAdmin(admin.ModelAdmin):
    list_display = ("uzytkownik", "dzial")
    fields = ("uzytkownik", "dzial")

