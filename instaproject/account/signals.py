from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from .models import Profile  # Profile is in account.models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
# from .tasks import send_welcome_email

User = get_user_model()
@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
        print(f"Profile created for {instance.username}")

@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def save_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()
        print(f"Profile saved for {instance.username}")


#celery task
# User = get_user_model()
# @receiver(post_save, sender=User)
# def send_welcome_on_create(sender, instance, created, **kwargs):
#     # run only on create, and if email exists
#     if created and instance.email:
#         # fire task asynchronously
#         send_welcome_email.delay(instance.id)




