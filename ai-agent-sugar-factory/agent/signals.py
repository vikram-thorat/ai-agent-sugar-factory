# agent/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import CaneyardWeight, CounterIssue, CompostSaleView, Notice, DeviceToken
from agent.fcm import send_to_tokens, send_to_topic

@receiver(post_save, sender=CaneyardWeight)
def on_new_tonnage(sender, instance, created, **kwargs):
    if not created:
        return
    farmer_cd = getattr(instance, 'farmer_cd', None)
    if not farmer_cd:
        return
    title = "नवीन खेप आली"
    body = f"नोंदणी: {instance.registration_no} — वजन: {instance.net_wt} टन"
    tokens = list(DeviceToken.objects.filter(farmer_cd=str(farmer_cd), active=True).values_list('token', flat=True))
    if tokens:
        send_to_tokens(tokens, title, body, data={"type":"tonnage","reg":str(instance.registration_no)})
    else:
        send_to_topic(f"farmer_{farmer_cd}", title, body, data={"type":"tonnage"})

@receiver(post_save, sender=Notice)
def on_notice_saved(sender, instance, **kwargs):
    if not instance.is_active:
        return
    title = instance.title or "नवीन परिपत्रक"
    body = (instance.short_text or (instance.description or "")[:120])
    send_to_topic('all', title, body, data={"type":"notice","id":str(instance.id)})
