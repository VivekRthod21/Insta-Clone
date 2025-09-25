from django.contrib import admin

# Register your models here.

from .models import *


class MessageAdmin(admin.ModelAdmin):
     fields = ["sender","receiver","content"]


admin.site.register(Message,MessageAdmin)
admin.site.register(Block)

