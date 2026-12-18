from django import forms

from .models import Przypisanie, Zgloszenie 


class FormularzZgloszenia(forms.ModelForm):
    class Meta:
        model = Zgloszenie
        fields = ["email", "tresc"]

class FormularzPrzypisaniaReklamacji(forms.ModelForm):
    class Meta:
        model = Przypisanie
        fields = ["dzial"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["dzial"].disabled = True
