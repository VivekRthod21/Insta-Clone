
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from account.views import *
from .views import *
from django.urls import path , include
from . import views 


app_name = 'message'

urlpatterns = [
#    path('messages/', MessageListView.as_view(), name='message_list'),
#    path('chat/<int:room_name>/', views.chat_room, name='chat_room'),

    # for message
    path('messages/', MessageView.as_view(), name='message_list'),
    path('messages/<int:room_name>/', MessageView.as_view(), name='chat_room'),

    
    # for block and unblock
    path("block/<int:user_id>/", views.block_user, name="block-user"),
    path("unblock/<int:user_id>/", views.unblock_user, name="unblock-user"),

    # clear chat
    path("clear/<int:user_id>/", views.clear_chat, name="clear-chat"),
]





from django.conf.urls.static import static
from django.conf import settings

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
