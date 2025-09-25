# social/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Post, Comment
class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)
    avatar = forms.ImageField(required=False)

    class Meta:
        model = User
        fields = ('username', 'email', 'avatar', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': '!w-full form-control rounded-lg border-gray-300 focus:border-indigo-500 focus:ring-indigo-500',
                'placeholder': 'Username'
            }),
            'email': forms.EmailInput(attrs={
                'class': '!w-full form-control rounded-lg border-gray-300 focus:border-indigo-500 focus:ring-indigo-500',
                'placeholder': 'Email'
            }),
            'avatar': forms.ClearableFileInput(attrs={
                'class': '!w-full form-control rounded-lg border-gray-300 focus:border-indigo-500 focus:ring-indigo-500'
            }),
            'password1': forms.PasswordInput(attrs={
                'class': '!w-full form-control rounded-lg border-gray-300 focus:border-indigo-500 focus:ring-indigo-500',
                'placeholder': 'Password'
            }),
            'password2': forms.PasswordInput(attrs={
                'class': '!w-full form-control rounded-lg border-gray-300 focus:border-indigo-500 focus:ring-indigo-500 ',
                'placeholder': 'Confirm Password'
            }),
        }
      


    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].help_text = None
        self.fields['password2'].help_text = None




class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)
        widgets = {'text': forms.Textarea(attrs={'rows': 2})}







from django import forms
from .models import User
from django.contrib.auth import get_user_model

User = get_user_model()
class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['avatar', 'bio', 'website']
        widgets = {
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'website': forms.URLInput(attrs={'class': 'form-control'}),
        }



from .models import Post

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["file", "caption", "location"]



        


from django import forms
from .models import Story

class StoryForm(forms.ModelForm):
    class Meta:
        model = Story
        fields = ["story_caption", "file"]

        widgets = {
            "story_caption": forms.TextInput(attrs={
                "class": "w-full mt-3 rounded-lg border-gray-300 focus:border-indigo-500 focus:ring-indigo-500",
                "placeholder": "What’s on your mind?"
            }),
            "file": forms.ClearableFileInput(attrs={
                "class": "hidden",   # because you styled with label click
                "accept": "image/*,video/*"
            })
        }

        labels = {
            "story_caption": "Caption",
            "file": "Upload Story",
        }

        error_messages = {
            "story_caption": {
                "required": "Please write something."
            },
            "file": {
                "required": "Please upload an image or video."
            }
        }