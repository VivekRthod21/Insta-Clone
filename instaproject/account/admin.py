from django.contrib import admin
from django.contrib.auth.models import User
from .models import *
from django.contrib import admin
from django.contrib.auth import get_user_model

User = get_user_model()   # gets your custom User or default User


admin.site.register(User)
admin.site.register(Post)
admin.site.register(Like)
admin.site.register(Follow)
admin.site.register(SavedPost)
admin.site.register(Notification)
admin.site.register(Comment)
admin.site.register(FollowRequest)
admin.site.register(Profile)
admin.site.register(Story)


