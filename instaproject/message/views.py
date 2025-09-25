from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView, ListView, DetailView, TemplateView
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from account.models import Follow 
from account.models import *
from django.contrib.auth.decorators import login_required
from django.db.models import Q



# @login_required
# def chat_room(request, room_name):
#     search_query = request.GET.get('search', '')
#     # room_name is other user's username
#     other_user = get_object_or_404(User, username=room_name)
#     # messages between current user and other
#     chats = Message.objects.filter(
#         (Q(sender=request.user) & Q(receiver=other_user)) |
#         (Q(receiver=request.user) & Q(sender=other_user))
#     ).order_by('timestamp')

#     if search_query:
#         chats = chats.filter(content__icontains=search_query)

#     # prepare sidebar: all other users + last message preview
#     users = User.objects.exclude(id=request.user.id)
#     user_last_messages = []
#     for user in users:
#         last_message = Message.objects.filter(
#             (Q(sender=request.user) & Q(receiver=user)) |
#             (Q(receiver=request.user) & Q(sender=user))
#         ).order_by('-timestamp').first()
#         user_last_messages.append({'user': user, 'last_message': last_message})
#     user_last_messages.sort(key=lambda x: x['last_message'].timestamp if x['last_message'] else None, reverse=True)

#     return render(request, 'chat.html', {
#         'room_name': room_name,
#         'chats': chats,
#         'users': users,
#         'user_last_messages': user_last_messages,
#         'search_query': search_query,
#     })




from django.contrib.auth import get_user_model
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .models import Message
from collections import defaultdict
from django.utils.timezone import localtime


# User = get_user_model()

# class BaseMessageView(LoginRequiredMixin, TemplateView):
#     """Base class to provide chat users to both list & detail views."""
#     template_name = "account/messages.html"



#     def get_chat_users(self):
#         # Show following users + followers (merge both)
#         following_ids = Follow.objects.filter(follower=self.request.user).values_list("following_id", flat=True)
#         follower_ids = Follow.objects.filter(following=self.request.user).values_list("follower_id", flat=True)
#         all_user_ids = set(following_ids) | set(follower_ids)
#         return User.objects.filter(id__in=all_user_ids)

#     def get_context_data(self, **kwargs):
#         context = super().get_context_data(**kwargs)
#         context["chat_users"] = self.get_chat_users()
#         return context


# class MessageListView(BaseMessageView):
#     """Just list chat users (no active chat)."""
#     pass



# User = get_user_model()
# @login_required
# def chat_room(request, room_name):
#     """
#     Chat room between current user and other user (by ID).
#     """
#     # room_name will now be the other user's ID
#     other_user = get_object_or_404(User, id=room_name)

#     # fetch chat history between the two
#     chats = Message.objects.filter(
#         (Q(sender=request.user) & Q(receiver=other_user)) |
#         (Q(receiver=request.user) & Q(sender=other_user))
#     ).order_by('timestamp')



#      # group messages by date
#     grouped_chats = defaultdict(list)
#     for chat in chats:
#         chat_date = localtime(chat.timestamp).strftime("%B %d, %Y")  # e.g., April 8, 2023
#         grouped_chats[chat_date].append(chat)

#     # convert to an ordered dict to maintain order
#     grouped_chats = dict(grouped_chats)


#     # fetch all users for the sidebar (except current user)
#     users = User.objects.exclude(id=request.user.id)
    
#     return render(request, 'account/messages.html', 
#         {
#         'room_name': other_user.id,   # now room_name = other user ID
#         'other_user': other_user,
#         'grouped_chats': grouped_chats,  # <-- send grouped messages
#         'chats': chats,
#         'users': users,
#     })



from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404
from collections import defaultdict
from django.utils.timezone import localtime
from django.db.models import OuterRef, Subquery
User = get_user_model()

class MessageView(LoginRequiredMixin, TemplateView):
    template_name = "account/messages.html"
    
    def get_chat_users(self):
        following_ids = Follow.objects.filter(follower=self.request.user).values_list("following_id", flat=True)
        follower_ids = Follow.objects.filter(following=self.request.user).values_list("follower_id", flat=True)
        all_user_ids = set(following_ids) | set(follower_ids)

        # Subquery: get latest message for each user
        latest_message_subquery = Message.objects.filter(
            (Q(sender=self.request.user, receiver=OuterRef("id")) |
             Q(receiver=self.request.user, sender=OuterRef("id")))
        ).order_by("-timestamp").values("content")[:1]

        return User.objects.filter(id__in=all_user_ids).annotate(
            last_message=Subquery(latest_message_subquery)
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["chat_users"] = self.get_chat_users()

        room_name = self.kwargs.get("room_name")
        if room_name:
            other_user = get_object_or_404(User, id=room_name)
            chats = Message.objects.filter(
                (Q(sender=self.request.user, receiver=other_user) |
                 Q(receiver=self.request.user, sender=other_user))
            ).order_by('timestamp')

            grouped_chats = defaultdict(list)

            for chat in chats:
                chat_date = localtime(chat.timestamp).strftime("%B %d, %Y")
                grouped_chats[chat_date].append(chat)

            # message/views.py (chat room view)
            is_blocked = Block.objects.filter(
                blocker__in=[self.request.user, other_user],
                blocked__in=[self.request.user, other_user]
            ).exists()

            context.update({
                "room_name": other_user.id,
                "other_user": other_user,
                "grouped_chats": dict(grouped_chats),
                "chats": chats,
                'is_blocked': is_blocked,
            })

        return context



from .models import Block, User  # adjust import for your user model
from django.shortcuts import get_object_or_404, redirect


User = get_user_model()

@login_required
def block_user(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    if request.user != other_user:
        Block.objects.get_or_create(blocker=request.user, blocked=other_user)
    return redirect(request.META.get("HTTP_REFERER", "account:home"))

@login_required
def unblock_user(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    Block.objects.filter(blocker=request.user, blocked=other_user).delete()
    return redirect(request.META.get("HTTP_REFERER", "account:home"))







from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import JsonResponse, HttpResponseBadRequest
from django.db.models import Q
from django.apps import apps

@login_required
@require_POST
def clear_chat(request, user_id):
    other_user = get_object_or_404(request.user.__class__, id=user_id)
    if other_user.id == request.user.id:
        return HttpResponseBadRequest("Cannot clear chat with yourself.")

    # Get Message model dynamically (to avoid import loops)
    Message = apps.get_model('message', 'Message')  # change 'message' if your app name differs

    # Delete chat messages between current user and the other user
    Message.objects.filter(
        (Q(sender=request.user) & Q(receiver=other_user)) |
        (Q(sender=other_user) & Q(receiver=request.user))
    ).delete()

    # AJAX response or fallback redirect
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({"status": "ok"})
    return redirect(request.META.get("HTTP_REFERER", "account:home"))
