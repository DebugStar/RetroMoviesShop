"""Prenumeratos plano kūrimo / redagavimo forma (PA 2.27, 2.28) – Deimantė Mišeikytė."""
from django import forms

from .modeliai import PrenumeratosPlanas


class PrenumeratosPlanoForma(forms.ModelForm):
    MAKS_TRUKME_DIENOMIS = 3650

    class Meta:
        model = PrenumeratosPlanas
        fields = ["pavadinimas", "kaina", "trukme_dienomis", "maksimali_raiska"]
        labels = {
            "pavadinimas": "Plan name",
            "kaina": "Price (EUR)",
            "trukme_dienomis": "Duration (days)",
            "maksimali_raiska": "Maximum resolution",
        }
        widgets = {
            "kaina": forms.NumberInput(attrs={"step": "0.01", "min": "0.01"}),
            "trukme_dienomis": forms.NumberInput(attrs={"min": "1"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["pavadinimas"].required = True
        self.fields["maksimali_raiska"].empty_label = "Not limited"
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    def clean_pavadinimas(self):
        pavadinimas = self.cleaned_data["pavadinimas"].strip()
        kiti = PrenumeratosPlanas.objects.filter(pavadinimas__iexact=pavadinimas)
        if self.instance.pk:
            kiti = kiti.exclude(pk=self.instance.pk)
        if kiti.exists():
            raise forms.ValidationError("A subscription plan with this name already exists.")
        return pavadinimas

    def clean_kaina(self):
        kaina = self.cleaned_data["kaina"]
        if kaina is None or kaina <= 0:
            raise forms.ValidationError("Price must be greater than 0.")
        return kaina

    def clean_trukme_dienomis(self):
        trukme = self.cleaned_data["trukme_dienomis"]
        if trukme is None or not (1 <= trukme <= self.MAKS_TRUKME_DIENOMIS):
            raise forms.ValidationError(f"Duration must be between 1 and {self.MAKS_TRUKME_DIENOMIS} days.")
        return trukme
