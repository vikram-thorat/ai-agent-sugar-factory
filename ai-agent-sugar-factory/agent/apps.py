# agent/apps.py
from django.apps import AppConfig

class AgentConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'agent'

    def ready(self):
        import agent.signals  # ✅ signals load होतील
        from agent.fcm import init_firebase
        init_firebase()       # ✅ Firebase initialize होईल
