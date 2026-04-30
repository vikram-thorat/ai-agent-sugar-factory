# agent/fcm.py
import os
import logging
from firebase_admin import credentials, initialize_app, messaging
import firebase_admin

logger = logging.getLogger(__name__)

def init_firebase():
    try:
        if firebase_admin._apps:
            return
        key_path = os.environ.get("FCM_SERVICE_ACCOUNT")
        if not key_path or not os.path.exists(key_path):
            logger.warning("FCM service account path not set or file missing.")
            return
        cred = credentials.Certificate(key_path)
        initialize_app(cred)
        logger.info("Firebase Admin initialized.")
    except Exception as e:
        logger.exception("Failed to initialize Firebase Admin: %s", e)

def send_to_tokens(tokens, title, body, data=None):
    if not tokens:
        return None
    try:
        message = messaging.MulticastMessage(
            notification=messaging.Notification(title=title, body=body),
            data=(data or {}),
            tokens=tokens,
        )
        resp = messaging.send_multicast(message)
        # handle failures: resp.failure_count etc.
        return resp
    except Exception as e:
        logger.exception("FCM send_to_tokens failed: %s", e)
        return None

def send_to_topic(topic, title, body, data=None):
    print(f"🔥 Sending to topic={topic}, title={title}, body={body}, data={data}")
    try:
        message = messaging.Message(
            notification=messaging.Notification(title=title, body=body),
            data=(data or {}),
            topic=topic
        )
        resp = messaging.send(message)
        return resp
    except Exception as e:
        logger.exception("FCM send_to_topic failed: %s", e)
        return None
