
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy, reverse
from django.views.generic import CreateView, ListView, DetailView, TemplateView,UpdateView
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Post, User, Like, Follow, SavedPost, Follow, FollowRequest,Story,Notification
from .forms import *
from django.db.models import Q
from django.http import JsonResponse
from django.contrib import messages
from .forms import UserUpdateForm
from django.contrib.auth import get_user_model
from django.utils.decorators import method_decorator
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404, render, redirect
from django.views import View
from django.http import JsonResponse, HttpResponseForbidden
from django.db import models
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import ensure_csrf_cookie
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .models import Post, Like, Notification
from django.contrib.auth.mixins import LoginRequiredMixin


class SignUpView(CreateView):
    form_class = SignUpForm
    template_name = 'account/signup.html'
    success_url = reverse_lazy('account:login')

class CustomLoginView(LoginView):
    template_name = 'account/login.html'

    def form_valid(self, form):
        user = form.get_user()  # <-- correct user
        messages.success(self.request, f"Welcome back, {user.username}!")
        return super().form_valid(form)
 
    def get_success_url(self):
        user = self.request.user
        if user.is_superuser:
            messages.success(self.request, f"Welcome to Dashboard, {user.username}!")
            # redirect superusers to admin dashboard
            return reverse_lazy('dashboard:all_users')
        # Redirect to home or any page after login
        return reverse_lazy('account:home')
    


class CustomLogoutView(LogoutView):
    login_url = reverse_lazy('account:login')  # where to redirect if not logged in
    next_page = reverse_lazy('account:login')  # where to go after logout

    def dispatch(self, request, *args, **kwargs):
        messages.success(request, "You have been logged out successfully.")
        return super().dispatch(request, *args, **kwargs)
    

@method_decorator(ensure_csrf_cookie, name="dispatch")
class HomeView(LoginRequiredMixin, ListView):
    model = Post
    template_name = 'account/home.html'
    context_object_name = 'posts'
    paginate_by = 10

    def get_queryset(self):
        # show posts by people the user follows + own posts
        user = self.request.user
        following_users = user.following_set.values_list('following_id', flat=True)
        return Post.objects.filter(author__id__in=list(following_users) + [user.id]).order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

         # Mark each post with whether the user liked it
        for post in context['posts']:
            post.is_liked = post.likes.filter(user=user).exists()

        # ✅ STORIES
        following_users = user.following_set.values_list("following_id", flat=True)
        stories = Story.objects.filter(
            user__in=list(following_users) + [user.id],
            expires_at__gt=timezone.now()
        ).order_by("-created_at")
        context["stories"] = stories

        # ✅ PENDING FOLLOW REQUESTS
        context['pending_requests'] = FollowRequest.objects.filter(
            to_user=user,
            is_accepted=False
        ).order_by('-created_at')

        # ✅ SUGGESTIONS
        if user.is_authenticated:
            all_users = User.objects.exclude(id=user.id)
            following_ids = set(
                Follow.objects.filter(follower=user)
                              .values_list('following_id', flat=True)
            )
            for u in all_users:
                u.is_following = u.id in following_ids
            context['suggestions'] = all_users
        else:
            context['suggestions'] = []

         # ✅ NOTIFICATIONS for like 
        context['notifications'] = Notification.objects.filter(
            recipient=user,
            is_read=False
        ).order_by('-created_at')[:10]  # Show latest 10

        return context




# class ProfileView(DetailView):
#     model = User
#     template_name = 'account/profile.html'
#     context_object_name = 'profile_user'
#     slug_field = 'username'
#     slug_url_kwarg = 'username'

#     def get_context_data(self, **kwargs):
#         ctx = super().get_context_data(**kwargs)
#         profile_user = self.get_object()
#         # peronal_posts = Post.objects.filter(author=profile_user).order_by('-created_at')
#         ctx['posts'] = profile_user.posts.all().order_by('-created_at')
#         ctx['posts_count'] = profile_user.posts.count()

#         # Stories
#         ctx['stories'] = profile_user.stories.all().order_by('-created_at')  

#         if self.request.user.is_authenticated:
#             ctx['is_following'] = Follow.objects.filter(
#                 follower=self.request.user,
#                 following=profile_user
#             ).exists()

#             ctx['follow_request_sent'] = FollowRequest.objects.filter(
#                 from_user=self.request.user,
#                 to_user=profile_user,
#                 is_accepted=False
#             ).exists()

#             # optional: show if THEY requested to follow YOU (to show Accept button somewhere)
#             ctx['follow_request_received'] = FollowRequest.objects.filter(
#                 from_user=profile_user,
#                 to_user=self.request.user,
#                 is_accepted=False
#             ).exists()
            
#         # ctx["personal_posts"] = peronal_posts
#         ctx['followers_count'] = Follow.objects.filter(following=profile_user).count()
#         ctx['following_count'] = Follow.objects.filter(follower=profile_user).count()
#         return ctx


class ProfileView(DetailView):
    model = User
    template_name = 'account/profile.html'
    context_object_name = 'profile_user'
    slug_field = 'username'
    slug_url_kwarg = 'username'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        profile_user = self.get_object()
        user = self.request.user

        # Stories and counts
        ctx['stories'] = profile_user.stories.all().order_by('-created_at')  
        ctx['posts_count'] = profile_user.posts.count()
        ctx['followers_count'] = Follow.objects.filter(following=profile_user).count()
        ctx['following_count'] = Follow.objects.filter(follower=profile_user).count()

        # Follow / request info
        if user.is_authenticated:
            ctx['is_following'] = Follow.objects.filter(
                follower=user,
                following=profile_user
            ).exists()

            ctx['follow_request_sent'] = FollowRequest.objects.filter(
                from_user=user,
                to_user=profile_user,
                is_accepted=False
            ).exists()

            ctx['follow_request_received'] = FollowRequest.objects.filter(
                from_user=profile_user,
                to_user=user,
                is_accepted=False
            ).exists()

            # 🔑 Main visibility logic
        if not profile_user.is_private:  
            # Public account → always show posts
            ctx['show_posts'] = True
            ctx['posts'] = profile_user.posts.all().order_by('-created_at')
        else:
            # Private account → only show posts if mutual follow or own profile
            is_following = Follow.objects.filter(follower=user, following=profile_user).exists()
            is_follower = Follow.objects.filter(follower=profile_user, following=user).exists()
            if user == profile_user or (is_following and is_follower):
                ctx['show_posts'] = True
                ctx['posts'] = profile_user.posts.all().order_by('-created_at')
            else:
                ctx['show_posts'] = False
                ctx['posts'] = []  # empty if private

        return ctx


# account/views.py
from django.http import JsonResponse
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin

class TogglePrivacyView(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        user = request.user
        user.is_private = not user.is_private
        user.save()
        return JsonResponse({
            "status": "success",
            "is_private": user.is_private,
            "message": "Your account is now Private" if user.is_private else "Your account is now Public"
        })


class PostDetailView(DetailView):
    model = Post
    template_name = 'account/post_detail.html'
    context_object_name = 'post'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['comment_form'] = CommentForm()
        return ctx




class ToggleLikeView(LoginRequiredMixin, View):
    def post(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        
        # Get or create a like object
        like, created = Like.objects.get_or_create(user=request.user, post=post)

        if not created:
            # Unlike action
            like.delete()
            liked = False

            # Try to find the existing notification and delete it if it exists
            notification = Notification.objects.filter(
                recipient=post.author,
                sender=request.user,
                post=post
            ).first()

            if notification:
                notification.delete()

        else:
            # Like action
            liked = True

            # Check if a notification already exists for this action
            notification = Notification.objects.filter(
                recipient=post.author,
                sender=request.user,
                post=post
            ).first()

            if notification:
                # If the notification exists, update the timestamp
                notification.timestamp = timezone.now()
                notification.save()
            else:
                # Create a new notification if one doesn't exist
                if post.author != request.user:  # Avoid self-notification
                    Notification.objects.create(
                        recipient=post.author,
                        sender=request.user,
                        post=post,
                        message=f"{request.user.username} liked your post."
                    )

        # Get the updated like count
        like_count = Like.objects.filter(post=post).count()

        # Return the response as JSON
        return JsonResponse({
            "liked": liked,
            "like_count": like_count,
        })



class ToggleFollowView(LoginRequiredMixin, View):
    def post(self, request, username):
        target = get_object_or_404(User, username=username)
        if target == request.user:
            return redirect('account:profile', username=username)
        follow, created = Follow.objects.get_or_create(follower=request.user, following=target)
        if not created:
            follow.delete()
        return redirect(request.META.get('HTTP_REFERER', reverse('account:profile', args=[username])))
    
    

class MyProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'account/profile.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        profile = self.request.user.profile  # Current user's profile
        posts = Post.objects.filter(user=self.request.user).order_by('-created_at')
        context['profile'] = profile
        context['posts'] = posts
        return context



User = get_user_model()

class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = UserUpdateForm
    template_name = 'account/profile_update.html'

    def get_object(self):
        # Always return the logged-in user object
        return self.request.user

    def get_success_url(self):
        return reverse_lazy('account:profile', kwargs={'username': self.request.user.username})


User = get_user_model()

class AjaxUserSearchView(View):
    def get(self, request):
        query = request.GET.get('q', '').strip()
        if not query:
            return JsonResponse({'users': []})

        users = User.objects.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        ).exclude(id=request.user.id)[:10]  # Limit results

        data = []
        for user in users:
            data.append({
                'username': user.username,
                'full_name': f"{user.first_name} {user.last_name}".strip(),
                'avatar': user.profile.image.url if hasattr(user, 'profile') and user.profile.image else '/static/default-avatar.png',
                'is_following': Follow.objects.filter(follower=request.user, following=user).exists(),
                'profile_url': f"/accounts/profile/{user.username}/"
            })
        return JsonResponse({'users': data})


User = get_user_model()


User = get_user_model()


class SendFollowRequestView(LoginRequiredMixin, View):
    def post(self, request, username):
        target = get_object_or_404(User, username=username)
        print("send follow request to .........", target)
        if target == request.user:
            return redirect("account:profile", username=username)

        # already following? do nothing
        if Follow.objects.filter(follower=request.user, following=target).exists():
            messages.info(request, f"You're already following {target.username}.")
            return redirect("account:profile", username=target.username)

        # create pending request (idempotent)
        obj, created = FollowRequest.objects.get_or_create(
            from_user=request.user, to_user=target, defaults={"is_accepted": False}
        )
        if created:
            messages.success(request, f"Follow request sent to {target.username}.")
        else:
            messages.info(request, f"Request already sent to {target.username}.")

        return redirect("account:profile", username=target.username)



class FollowRequestsListView(LoginRequiredMixin, ListView):
    template_name = "account/sidebar.html"
    context_object_name = "requests"

    print("follow request view is called")
    def get_queryset(self):
        return (
            FollowRequest.objects
            .filter(to_user=self.request.user, is_accepted=False)
            .select_related("from_user")
            .order_by("-created_at")
        )


class AcceptFollowRequestView(LoginRequiredMixin, View):
    def post(self, request, pk):
        fr = get_object_or_404(
            FollowRequest, pk=pk, to_user=request.user, is_accepted=False
        )
        fr.is_accepted = True
        fr.save()

        # create actual follow relationship (from requester → you)
        Follow.objects.get_or_create(follower=fr.from_user, following=request.user)
        messages.success(request, f"You have acccepted request from {fr.from_user.username} .")
        return redirect("account:home") # changed


class RejectFollowRequestView(LoginRequiredMixin, View):
    def post(self, request, pk):
        fr = get_object_or_404(
            FollowRequest, pk=pk, to_user=request.user, is_accepted=False
        )
        fr.delete()
        messages.info(request, "Follow request rejected.")
        return redirect("account:home")  # changed



class FollowersListView(ListView):
    template_name = 'account/followerslist.html'
    context_object_name = 'followers'

    def get_queryset(self):
        user = get_object_or_404(User, username=self.kwargs['username'])
        return user.followers_set.all()  # Assuming `related_name='followers'` in your model


class FollowingListView(ListView):
    template_name = 'account/followerslist.html'
    context_object_name = 'following'

    def get_queryset(self):
        user = get_object_or_404(User, username=self.kwargs['username'])
        return user.following_set.all()  # Assuming `related_name='following'` in your model



class CreatePostView(View):
    def get(self, request):
        return render(request, "home.html")

    def post(self, request):
        file = request.FILES.get('file')
        location = request.POST.get('location')
        caption = request.POST.get('caption')

        if not file:
            messages.error(request, "Please upload an image.")
            return redirect("account:home")

        post = Post.objects.create(
            author=request.user,  # assuming Post model has a user field
            file=file,
            location=location,
            caption=caption
        )
        messages.success(request, "Post created successfully!")
        return redirect("account:home")


from django.utils.timesince import timesince
from django.http import JsonResponse

class CommentCreateView(LoginRequiredMixin, View):
    def post(self, request, post_id):
        post = get_object_or_404(Post, id=post_id)
        text = (request.POST.get('text') or "").strip()

        if not text:
            return JsonResponse({'success': False, 'error': 'Comment cannot be empty.'}, status=400)

        comment = Comment.objects.create(
            post=post,
            author=request.user,
            text=text
        )

        return JsonResponse({
            'success': True,
            'username': request.user.username,
            'avatar_url': request.user.avatar.url if request.user.avatar else None,
            'profile_url': reverse('account:profile', args=[request.user.username]),
            'text': comment.text,
            'created_at': timesince(comment.created_at) + " ago"
        })





from django.db.models import Exists, OuterRef


class HomeFeedView(LoginRequiredMixin, ListView):
    model = Post
    template_name = "home.html"
    context_object_name = "posts"

    def get_queryset(self):
        following_ids = Follow.objects.filter(
            follower=self.request.user
        ).values_list("following_id", flat=True)

        qs = Post.objects.filter(
            author__in=list(following_ids) + [self.request.user.id]
        ).select_related("author").order_by("-created_at")

        # annotate is_saved for the current user
        return qs.annotate(
            is_saved=Exists(
                SavedPost.objects.filter(user=self.request.user, post=OuterRef("pk"))
            )
        )


from django.http import JsonResponse
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from .forms import StoryForm
from .models import Story

from django.shortcuts import render, redirect
from django.contrib import messages
from django.urls import reverse_lazy
from .forms import StoryForm
from django.http import HttpResponseRedirect

class StoryCreateView(LoginRequiredMixin, CreateView):
    model = Story
    form_class = StoryForm
    template_name = "account/home.html"  # Make sure this is the template with the modal
    success_url = reverse_lazy("account:home")  # Redirect URL after success

    def form_valid(self, form):
        # Save the story object but don't commit immediately
        story = form.save(commit=False)
        story.user = self.request.user  # Attach the user to the story
        story.save()

        # Create a success message (not needed for AJAX, but useful for the user feedback in the future)
        messages.success(self.request, "Your story has been uploaded and will be visible for 24 hours.")

        # Redirect the user to the success URL
        return HttpResponseRedirect(self.success_url)

    def form_invalid(self, form):
        # You can use Django's built-in messages to handle form errors (will show on the template)
        messages.error(self.request, "There was an error with your submission. Please try again.")
        return render(self.request, self.template_name, {'form': form})


# class StoryCreateView(LoginRequiredMixin, CreateView):
#     model = Story
#     form_class = StoryForm
#     template_name = "account/home.html"  # Make sure this is the template with the modal
#     success_url = reverse_lazy("account:home")   # You can keep this for redirection, but will use AJAX for now

#     def form_valid(self, form):
#         # Save the story object but don't commit immediately
#         story = form.save(commit=False)
#         story.user = self.request.user  # Attach the user to the story
#         story.save()

#         # Create a success message (not needed for AJAX, but useful for the user feedback in the future)
#         messages.success(self.request, "Your story has been uploaded and will be visible for 24 hours.")

#         # Return a JSON response with the success status and additional data
#         return JsonResponse({
#             'status': 'success',
#             'message': 'Story uploaded successfully!',
#             'story_id': story.id,
#             'story_content': story.file.url,  # Or any other fields you want to send back
#         })
    
#     def form_invalid(self, form):
#         # Return errors if the form is invalid
#         return JsonResponse({
#             'status': 'error',
#             'errors': form.errors
#         }, status=400)





@login_required
def delete_story(request, pk):
    story = get_object_or_404(Story, pk=pk)

    if story.user == request.user:  # only owner can delete
        story.delete()
        messages.success(request, "Your story was deleted successfully.")
    else:
        messages.error(request, "You cannot delete someone else’s story.")

    return redirect("account:profile", username=request.user.username)



@login_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    post.delete()
    messages.success(request, "Post deleted successfully!")
    return redirect('account:profile')  # Or 'home' if deleting from feed



from django.views.decorators.http import require_POST
from django.http import JsonResponse, HttpResponseBadRequest, HttpResponseNotAllowed


@login_required
@require_POST
def toggle_save_post(request):
    post_id = request.POST.get("post_id")
    if not post_id:
        return HttpResponseBadRequest("missing post_id")
    post = get_object_or_404(Post, pk=post_id)

    saved_obj, created = SavedPost.objects.get_or_create(user=request.user, post=post)
    if created:
        saved = True
        messages.success(request, "Post saved!")
    else:
        saved_obj.delete()
        saved = False
        messages.info(request, "Removed from saved.")

    # you can also return count if you want
    return JsonResponse({"saved": saved})


@method_decorator(login_required, name='dispatch')
class SavedPostsView(LoginRequiredMixin, ListView):
    template_name = 'account/saved_posts.html'
    context_object_name = 'saved_posts'
    paginate_by = 12

    def get_queryset(self):
        return (
            SavedPost.objects
            .filter(user=self.request.user)
            .select_related('post', 'post__author')
            .order_by('-saved_at')
        )




# reports/views.py
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from .models import Report
from account.models import Post

@login_required
@csrf_exempt
def ajax_report_post(request, post_id):
    if request.method == "POST":
        post = get_object_or_404(Post, id=post_id)
        reason = request.POST.get("reason")
        details = request.POST.get("details", "")

        if Report.objects.filter(reporter=request.user, post=post).exists():
            return JsonResponse({"success": False, "message": "You already reported this post."})

        Report.objects.create(
            reporter=request.user,
            post=post,
            reason=reason,
            details=details
        )
        return JsonResponse({"success": True, "message": "Report submitted successfully."})

    return JsonResponse({"success": False, "message": "Invalid request."})
