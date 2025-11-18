from django.core.mail import EmailMessage
from django.conf import settings
def sent_mail(subject, message, recipient_list =[], from_email = settings.DEFAULT_FROM_EMAIL):
    email = EmailMessage(subject, message, from_email, recipient_list)
    email.content_subtype = 'html'
    email.send()
    