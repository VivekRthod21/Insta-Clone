
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from account.views import *
from .views import *
from dashboard.views import SolveReportView


app_name = 'account'

urlpatterns = [
    path('signup/', views.SignUpView.as_view(), name='signup'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),

    path('', views.HomeView.as_view(), name='home'),
    path('post/<int:pk>/delete/',delete_post, name='delete_post'),
    path('post/<int:pk>/', views.PostDetailView.as_view(), name='post_detail'),
    path('post/<int:post_id>/comment/', views.CommentCreateView.as_view(), name='comment_create'),
    path('post/<int:pk>/like/', ToggleLikeView.as_view(), name="toggle-like"),
    path("posts/toggle-save/", views.toggle_save_post, name="toggle_save_post"),
    path("saved/", views.SavedPostsView.as_view(), name="saved_posts"),
    #for create post
    path('create/', CreatePostView.as_view(), name='create-post'),
    path("", HomeFeedView.as_view(), name="feed"),

    

    #for profile
    path('profile/edit/',views.ProfileUpdateView.as_view(), name='profile_edit'),
    path('profile/<slug:username>/', views.ProfileView.as_view(), name='profile'),
    path('profile/<slug:username>/follow/', views.ToggleFollowView.as_view(), name='follow'),

    #toggle follow and unfollow
    path('follow/<str:username>/',views.ToggleFollowView.as_view(), name='toggle_follow'),  # for follow/unfollow

    #for search users
    path('ajax/search-users/', views.AjaxUserSearchView.as_view(), name='ajax_user_search'),  #for search


     # Follow requests
    path("follow/request/<slug:username>/", views.SendFollowRequestView.as_view(), name="send_follow_request"),
    path("follow/requests/", views.FollowRequestsListView.as_view(), name="follow_requests"),
    path("follow/requests/<int:pk>/accept/", views.AcceptFollowRequestView.as_view(), name="accept_follow_request"),
    path("follow/requests/<int:pk>/reject/", views.RejectFollowRequestView.as_view(), name="reject_follow_request"),


    #for followers and following list
    path('followers/<str:username>/', views.FollowersListView.as_view(), name='followers_list'),
    path('following/<str:username>/', views.FollowingListView.as_view(), name='following_list'),

    #for private account
    path("toggle-privacy/", views.TogglePrivacyView.as_view(), name="toggle_privacy"),



    #for story
    path("story/upload/", StoryCreateView.as_view(), name="upload_story"),
    path("story/<int:pk>/delete/", delete_story, name="delete_story"),


    #for report
    path("ajax/report/<int:post_id>/", views.ajax_report_post, name="ajax_report_post"),
    


     # Password Reset
    path('password-reset/', 
         auth_views.PasswordResetView.as_view(
             template_name='account/password_reset.html',
             email_template_name='account/password_reset_email.html',
             subject_template_name='account/password_reset_subject.txt',
             success_url=reverse_lazy('account:password_reset_done')

         ),
         name='password_reset'),

    path('password-reset/done/', 
         auth_views.PasswordResetDoneView.as_view(
             template_name='account/password_reset_done.html'
         ),
         name='password_reset_done'),

    path('password-reset-confirm/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(
             template_name='account/password_reset_confirm.html',
             success_url=reverse_lazy('account:password_reset_complete')
         ),
         name='password_reset_confirm'),

    path('password-reset-complete/', 
         auth_views.PasswordResetCompleteView.as_view(
             template_name='account/password_reset_complete.html'
         ),
         name='password_reset_complete'),




]
