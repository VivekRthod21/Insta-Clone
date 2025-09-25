
# social/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.db import models
from django.conf import settings
from datetime import timedelta

# Base model
class BaseModel(models.Model):
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True  # This ensures no separate table is created


class User(BaseModel, AbstractUser):
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bio = models.TextField(blank=True)
    website = models.URLField(blank=True)
    is_private = models.BooleanField(default=False)
    

    
    # any other fields

    def __str__(self):
        return self.username




class Post( BaseModel):
    author = models.ForeignKey(User, related_name='posts', on_delete=models.CASCADE)
    file = models.FileField(upload_to='posts/',null=True, blank=True)
    caption = models.TextField(blank=True)
    location = models.CharField(max_length=255, blank=True)
    is_shared = models.BooleanField(default=False)
    

    def is_video(self):
        return self.file and self.file.url.lower().endswith(('.mp4', '.mov', '.avi', '.mkv'))
    
    def is_image(self):
        return self.file and self.file.url.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp'))
    


    class Meta:
        ordering = ["-created_at"]


    def __str__(self):
        return f"{self.author.username} - {self.created_at:%Y-%m-%d %H:%M}"

    @property
    def like_count(self):
        return self.likes.count()

    @property
    def comment_count(self):
        return self.comments.count()



class Comment( BaseModel):
    post = models.ForeignKey(Post, related_name='comments', on_delete=models.CASCADE)
    author = models.ForeignKey(User, related_name='comments', on_delete=models.CASCADE)
    text = models.TextField()

    def __str__(self):
        return f"{self.author.username} - {self.created_at:%Y-%m-%d %H:%M}"
    
    

class Like(BaseModel):
    user = models.ForeignKey(User, related_name='likes', on_delete=models.CASCADE)
    post = models.ForeignKey(Post, related_name='likes', on_delete=models.CASCADE)
    
    class Meta:
        unique_together = ('user', 'post')
    


class Follow( BaseModel):
    follower = models.ForeignKey(User, related_name='following_set', on_delete=models.CASCADE)
    following = models.ForeignKey(User, related_name='followers_set', on_delete=models.CASCADE)
   

    class Meta:
        unique_together = ('follower', 'following')



class SavedPost(BaseModel):
    user = models.ForeignKey(User, related_name='saved_posts', on_delete=models.CASCADE)
    post = models.ForeignKey(Post, related_name='saved_by', on_delete=models.CASCADE)
    saved_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ('user', 'post')



class FollowRequest(BaseModel):
    from_user = models.ForeignKey(User, related_name="follow_requests_sent", on_delete=models.CASCADE)
    to_user   = models.ForeignKey(User, related_name="follow_requests_received", on_delete=models.CASCADE)
    is_accepted = models.BooleanField(default=False)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["from_user", "to_user"], name="unique_follow_request")
        ]

    def __str__(self):
        return f"{self.from_user} → {self.to_user} ({'accepted' if self.is_accepted else 'pending'})"


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    image = models.ImageField(upload_to="profile_images/", blank=True, null=True)
    
    

class Story(BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="stories")
    story_caption = models.CharField(max_length=100, blank=True)
    file = models.FileField(upload_to="stories/")  # can be image or video
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(hours=24)  # auto expire after 24h
        super().save(*args, **kwargs)

    def is_active(self):
        return timezone.now() < self.expires_at


class SavedPost(BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_posts')
    post = models.ForeignKey('Post', on_delete=models.CASCADE, related_name='saves')
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'post')  # Prevent duplicate saves
        ordering = ("-saved_at",)

    def __str__(self):
        return f"{self.user.username} saved {self.post.id}"




class Notification(BaseModel):
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sent_notifications")
    post = models.ForeignKey("Post", on_delete=models.CASCADE, null=True, blank=True)
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.sender} → {self.recipient}: {self.message}"



class Report(models.Model):
    REPORT_REASONS = [
        ("spam", "Spam"),
        ("abuse", "Abusive Content"),
        ("nudity", "Nudity / Sexual Content"),
        ("violence", "Violence"),
        ("other", "Other"),
    ]

    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reports_made")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="reports")
    reason = models.CharField(max_length=20, choices=REPORT_REASONS)
    details = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("reporter", "post")
































































# class Message(BaseModel):
#     conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
#     sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
#     content = models.TextField(blank=True)  # text optional if only media
#     is_read = models.BooleanField(default=False)
#     timestamp = models.DateTimeField(default=timezone.now)

#     class Meta:
#         ordering = ('timestamp',)

    # def __str__(self):
    #     return f"{self.sender} -> conv {self.conversation_id}: {self.content[:30]}"


# from django.db import models
# from django.contrib.auth import get_user_model
# from django.utils import timezone

# User = get_user_model()

# def message_upload_to(instance, filename):
#     return f"messages/{instance.message.conversation_id}/{filename}"

# class Conversation(BaseModel):
#     user_a = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conv_as_a', blank=True, null=True)
#     user_b = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conv_as_b', blank=True, null=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     class Meta:
#         constraints = [
#             models.UniqueConstraint(fields=['user_a', 'user_b'], name='uniq_conversation_pair')
#         ]

#     @staticmethod
#     def get_or_create_between(u1, u2):
#         # enforce canonical order
#         a, b = (u1, u2) if u1.id < u2.id else (u2, u1)
#         obj, _ = Conversation.objects.get_or_create(user_a=a, user_b=b)
#         return obj

#     def participants(self):
#         return {self.user_a, self.user_b}
    

# class Message(BaseModel):
#     conversation = models.ForeignKey(Conversation, related_name='messages', on_delete=models.CASCADE, null=True, blank=True)
#     sender = models.ForeignKey(User, related_name='sent_messages', on_delete=models.CASCADE,null=True, blank=True)
#     recipient = models.ForeignKey(User, related_name='received_messages', on_delete=models.CASCADE, null=True, blank=True)
#     content = models.TextField()
#     timestamp = models.DateTimeField(default=timezone.now)
#     is_read = models.BooleanField(default=False)

#     class Meta:
#         ordering = ('timestamp',)

# class Attachment(BaseModel):
#     IMAGE = 'image'
#     VIDEO = 'video'
#     FILE = 'file'
#     TYPE_CHOICES = [(IMAGE, 'Image'), (VIDEO, 'Video'), (FILE, 'File')]

#     message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='attachments')
#     file = models.FileField(upload_to=message_upload_to)
#     type = models.CharField(max_length=10, choices=TYPE_CHOICES, default=FILE)
#     created_at = models.DateTimeField(auto_now_add=True)

