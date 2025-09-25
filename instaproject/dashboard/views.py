from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import TemplateView
from django.contrib.auth import get_user_model
from message.models import *
from account.models import * 
from django.db.models.functions import ExtractMonth
from django.utils import timezone
from datetime import timedelta
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.views import View
from django.db.models import Q, Count
from django.db.models import Count, F, ExpressionWrapper, IntegerField
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models.functions import TruncDate
from message.models import Message  

class AdminDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "dashboard/admindashboard.html"
    

    def test_func(self):
        # Only allow superusers
        return self.request.user.is_superuser
    
    

    def get_context_data(self, **kwargs):
        user = self.request.user
        ctx = super().get_context_data(**kwargs)
        ctx['user']=user
        msgs='Welcome to Admin Dashboard'
        ctx['msgs'] = msgs
       
        # Single optimized query for user stats
        user_stats = User.objects.aggregate(
            total_users=Count('id'),
            active_users=Count('id', filter=Q(is_active=True)),
            inactive_users=Count('id', filter=Q(is_active=False))
        )

        # Efficient distinct count for blocked users (still 1 query)
        blocked_users_count = Block.objects.values("blocked").distinct().count()

        # Add to context
        ctx.update(user_stats)
        ctx["blocked_users_count"] = blocked_users_count
        


         # monthly created users
        monthly_counts = [0] * 12
        users_by_month = (
            User.objects
            .annotate(month=ExtractMonth("date_joined"))
            .values("month")
            .annotate(count=Count("id"))
        )
        for entry in users_by_month:
            monthly_counts[entry["month"] - 1] = entry["count"]

        ctx["accounts_created_series"] = monthly_counts


        

        # Last 7 days filter (fix days as per your need, e.g., 7 or 30)
        one_week_ago = timezone.now() - timedelta(days=7)

        # Get counts grouped by user
        posts = (
            Post.objects.filter(created_at__gte=one_week_ago)
            .values("author_id")
            .annotate(post_count=Count("id"))
        )
        comments = (
            Comment.objects.filter(created_at__gte=one_week_ago)
            .values("author_id")
            .annotate(comment_count=Count("id"))
        )
        likes = (
            Like.objects.filter(created_at__gte=one_week_ago)
            .values("user_id")
            .annotate(like_count=Count("id"))
        )

        # Map counts into dict
        user_stats = {}

        # Posts
        for p in posts:
            user_stats[p["author_id"]] = {
                "posts": p["post_count"],
                "comments": 0,
                "likes": 0,
            }

        # Comments
        for c in comments:
            user_stats.setdefault(c["author_id"], {"posts": 0, "comments": 0, "likes": 0})
            user_stats[c["author_id"]]["comments"] = c["comment_count"]

        # Likes
        for l in likes:
            user_stats.setdefault(l["user_id"], {"posts": 0, "comments": 0, "likes": 0})
            user_stats[l["user_id"]]["likes"] = l["like_count"]

        # Calculate totals
        user_list = []
        for user_id, stats in user_stats.items():
            try:
                u = User.objects.get(id=user_id)
            except User.DoesNotExist:
                continue
            total = stats["posts"] + stats["comments"] + stats["likes"]
            user_list.append(
                {
                    "user": u,
                    "posts": stats["posts"],
                    "comments": stats["comments"],
                    "likes": stats["likes"],
                    "total": total,
                }
            )

        # Sort by total and take top 5
        top_users = sorted(user_list, key=lambda x: x["total"], reverse=True)[:5]

        ctx["top_users"] = top_users


         # all users
        ctx["all_users"] = User.objects.all()

        # blocked users list with who blocked them
        blocked_records = Block.objects.select_related("blocked", "blocker")
        ctx["blocked_records"] = blocked_records

        

        return ctx






User = get_user_model()

class MessageInsightsView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "dashboard/MessageInsights.html"

    def test_func(self):
        return self.request.user.is_superuser

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        # === Existing Logic: Conversation Users ===
        conversation_users = (
            User.objects.filter(
                Q(sent_messages__isnull=False) | Q(received_messages__isnull=False)
            )
            .distinct()
            .annotate(
                sent_count=Count("sent_messages", distinct=True),
                received_count=Count("received_messages", distinct=True),
            )
            .order_by("-sent_count", "-received_count")
        )

        for u in conversation_users:
            u.total_messages = u.sent_count + u.received_count

        ctx["conversation_users"] = conversation_users

        # === New Logic: Messages Per Day ===
        today = timezone.now().date()
        last_week = today - timedelta(days=6)

        messages_per_day = (
            Message.objects.filter(timestamp__date__gte=last_week)
            .annotate(day=TruncDate("timestamp"))
            .values("day")
            .annotate(count=Count("id"))
            .order_by("day")
        )

        labels = []
        data = []
        for i in range(7):
            day = last_week + timedelta(days=i)
            labels.append(day.strftime("%d %b"))
            match = next((m for m in messages_per_day if m["day"] == day), None)
            data.append(match["count"] if match else 0)

        ctx["messages_chart_labels"] = labels
        ctx["messages_chart_data"] = data

        return ctx




class PostInsightsView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "dashboard/post_insights.html"

    def test_func(self):
        return self.request.user.is_superuser

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        today = timezone.now().date()
        last_week = today - timedelta(days=6)

        # --- Posts per day ---
        posts_per_day = (
            Post.objects.filter(created_at__date__gte=last_week)
            .extra(select={"day": "date(created_at)"})
            .values("day")
            .annotate(count=Count("id"))
            .order_by("day")
        )

        daily_counts = []
        labels = []
        for i in range(7):
            day = last_week + timedelta(days=i)
            labels.append(day.strftime("%d %b"))
            match = next((p for p in posts_per_day if str(p["day"]) == str(day)), None)
            daily_counts.append(match["count"] if match else 0)

        ctx["posts_chart_labels"] = labels
        ctx["posts_chart_data"] = daily_counts

        # --- Posts per user (last 7 days) ---
        user_posts = (
            Post.objects.filter(created_at__date__gte=last_week)
            .values("author__username")
            .annotate(count=Count("id"))
            .order_by("-count")
        )

        user_labels = [u["author__username"] for u in user_posts]
        user_counts = [u["count"] for u in user_posts]

        ctx["user_chart_labels"] = user_labels
        ctx["user_chart_data"] = user_counts

        
        ctx["reports"] = Report.objects.select_related("post", "reporter")

        return ctx



class CityInsightsView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "dashboard/city_insights.html"

    def test_func(self):
        # Only admins/superusers allowed
        return self.request.user.is_superuser
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        # Count posts by location (top 6 + others)
        location_data = (
            Post.objects.values("location")
            .annotate(count=Count("id"))
            .order_by("-count")
        )

        labels = []
        data = []

        for item in location_data:
            if item["location"]:
                labels.append(item["location"])
                data.append(item["count"])

        ctx["location_labels"] = labels
        ctx["location_data"] = data


         # Users ranked by post count
        user_posts = (
            User.objects.annotate(post_count=Count("posts"))
            .order_by("-post_count")
        )
        ctx["user_posts"] = user_posts
        
         # ✅ Apply pagination (5 per page)
        paginator = Paginator(user_posts, 3)
        page = self.request.GET.get("page")
        ctx["user_posts"] = paginator.get_page(page)

        return ctx

User = get_user_model()



class ToggleUserActiveView(LoginRequiredMixin, UserPassesTestMixin, View):

    def test_func(self):
        return self.request.user.is_superuser

    def post(self, request, user_id):
        user = get_object_or_404(User, id=user_id)
        if user.is_superuser:
            return JsonResponse({"error": "Cannot deactivate superuser"}, status=400)

        user.is_active = not user.is_active
        user.save()

        return JsonResponse({
            "user_id": user.id,
            "is_active": user.is_active,
            "status": "activated" if user.is_active else "deactivated",
        })






class AllUsersView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "dashboard/all_users.html"

    def test_func(self):
        # Only admins/superusers allowed
        return self.request.user.is_superuser
    

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        all_users = User.objects.all()
        ctx["all_users"] = all_users
        return ctx
    



class SolveReportView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.is_superuser

    def post(self, request, report_id):
        try:
            report = Report.objects.get(id=report_id)
            report.delete()
            return JsonResponse({"success": True})
        except Report.DoesNotExist:
            return JsonResponse({"error": "Report not found"}, status=404)





