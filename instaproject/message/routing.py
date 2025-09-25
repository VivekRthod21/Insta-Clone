# chat/routing.py
from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    # use room_name as other user's username (safer than id when owner used usernames)
    # re_path(r"ws/chat/(?P<room_name>[^/]+)/$", consumers.ChatConsumer.as_asgi()),
    re_path(r"ws/chat/(?P<room_name>\w+)/$", consumers.ChatConsumer.as_asgi()),

]
