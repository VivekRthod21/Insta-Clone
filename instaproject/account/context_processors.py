from .models import Follow  # Import your Follow model

def followers_and_following_counts(request):
    followers_count = 0
    following_count = 0

    if request.user.is_authenticated:
        followers_count = Follow.objects.filter(following=request.user).count()
        following_count = Follow.objects.filter(follower=request.user).count()

    return {
        'followers_count': followers_count,
        'following_count': following_count,
    }


