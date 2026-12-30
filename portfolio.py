import member
from django.db import connection
from django.shortcuts import render
from django.urls import path
from django.views.decorators.http import require_safe


@require_safe
def home(request):
    return render(request, "index.html", {"portfolio": True, "total_users": 6,
                  "total_donors": 4, "total_recipients": 2, "total_blood_banks": 1})


@require_safe
def demo(request):
    tasks = ["Take a screen break", "Plan tomorrow’s tasks", "Update your journal"]
    if connection.vendor == "postgresql":
        with connection.cursor() as cursor:
            cursor.execute("SELECT title FROM portfolio.tasks ORDER BY id")
            tasks = [row[0] for row in cursor.fetchall()]
    return render(request, "portfolio.html", {"tasks": tasks, "live": connection.vendor == "postgresql"})


urlpatterns = [path("account/", member.page), path("api/member", member.api), path("", home, name="home"), path("demo/", demo)]
urlpatterns += [path("account/", member.page, name=label) for label in ['chat_room', 'profile']]
