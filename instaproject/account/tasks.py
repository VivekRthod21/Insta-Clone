# # account/tasks.py
# from celery import shared_task
# from django.template.loader import render_to_string
# from django.core.mail import EmailMultiAlternatives
# from django.conf import settings
# import logging

# logger = logging.getLogger(__name__)

# @shared_task(bind=True, max_retries=3, default_retry_delay=60)
# def send_welcome_email(self, user_id):
#     """
#     Sends welcome email to `user_id`. Retries on failure.
#     """
#     try:
#         from django.contrib.auth import get_user_model
#         User = get_user_model()
#         user = User.objects.get(pk=user_id)

#         # skip if no email
#         if not user.email:
#             logger.info("User %s has no email; skipping welcome mail", user_id)
#             print("User %s has no email; skipping welcome mail", user_id)
#             return

#         subject = f"Welcome to Instello, {user.username}!"
#         context = {"user": user}
#         text_body = render_to_string("emails/welcome.txt", context)
#         html_body = render_to_string("emails/welcome.html", context)

#         msg = EmailMultiAlternatives(subject, text_body, settings.DEFAULT_FROM_EMAIL, [user.email])
#         msg.attach_alternative(html_body, "text/html")
#         msg.send()
#         logger.info("Sent welcome email to %s", user.email)
#     except Exception as exc:
#         logger.exception("Failed to send welcome email to user %s", user_id)
#         # Retry with exponential backoff via Celery
#         raise self.retry(exc=exc)
