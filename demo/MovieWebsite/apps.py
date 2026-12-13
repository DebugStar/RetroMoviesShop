import os
import sys
import threading
import time
from django.apps import AppConfig
from django.db.models.signals import post_migrate

# Run recommendation timer every 1 hour (change to 60 for quick demo)
RECOMMENDATION_INTERVAL = 3600


def _start_recommendation_timer():
    def loop():
        from django.core.management import call_command
        from django.db import close_old_connections

        while True:
            time.sleep(RECOMMENDATION_INTERVAL)
            try:
                close_old_connections()
                call_command("generate_recommendations")
            except Exception as e:
                print(f"[Recommendation timer] Error: {e}")

    thread = threading.Thread(target=loop, daemon=True)
    thread.start()


def create_moderator_group(sender, **kwargs):
    from django.contrib.auth.models import Group, Permission
    from django.contrib.contenttypes.models import ContentType
    from .models import Profile
    
    ct = ContentType.objects.get_for_model(Profile)
    perm, _ = Permission.objects.get_or_create(
        codename='can_block_users',
        content_type=ct,
        defaults={'name': 'Can block and unblock users'}
    )
    group, _ = Group.objects.get_or_create(name='Moderator')
    group.permissions.add(perm)

class MoviewebsiteConfig(AppConfig):
    name = 'MovieWebsite'

    def ready(self):
        from . import signals
        post_migrate.connect(create_moderator_group, sender=self)

        # Start timer only when running the server (not during migrate/test)
        if "runserver" in sys.argv and (
            os.environ.get("RUN_MAIN") == "true" or "--noreload" in sys.argv
        ):
            _start_recommendation_timer()