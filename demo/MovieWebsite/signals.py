from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from django.utils import timezone
from .models import Moderatorius


@receiver(user_logged_in)
def moderatoriaus_prisijungimas(sender, request, user, **kwargs):
    """Moderatorius.paskutinio_prisijungimo_data"""
    Moderatorius.objects.filter(pk=user.pk).update(paskutinio_prisijungimo_data=timezone.localdate())
