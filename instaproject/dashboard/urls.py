from django.urls import path
from . import views
from dashboard.views import *

app_name = "dashboard"

urlpatterns = [
    path("", views.AdminDashboardView.as_view(), name="admin_dashboard"),
    path("message_insights", views.MessageInsightsView.as_view(), name="message_insights"),
    path("post_insights", views.PostInsightsView.as_view(), name="post_insights"),
    path("city_insights", views.CityInsightsView.as_view(), name="city_insights"),

    path("toggle-user/<int:user_id>/", views.ToggleUserActiveView.as_view(), name="toggle_user"),

    path("all_users", views.AllUsersView.as_view(), name="all_users"),

    
    path("report/<int:report_id>/solve/", SolveReportView.as_view(), name="solve_report"),







]
