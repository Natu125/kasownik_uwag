from django.contrib import admin
from django.urls import path

from zgloszenia.views import dodaj_zgloszenie, wejscie_do_panelu


urlpatterns = [
    path("", dodaj_zgloszenie, name="dodaj_zgloszenie"),
    path("admin/", admin.site.admin_view(wejscie_do_panelu)),
    path("admin/", admin.site.urls),
]