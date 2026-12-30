from django.shortcuts import render
from django.urls import path
from django.views.decorators.http import require_safe


@require_safe
def home(request):
    return render(request, "index.html", {"portfolio": True, "total_users": 6,
                  "total_donors": 4, "total_recipients": 2, "total_blood_banks": 1})


@require_safe
def demo(request):
    return render(request, "portfolio.html")


urlpatterns = [path("", home, name="home"), path("demo/", demo)]
urlpatterns += [path("demo/", demo, name=label) for label in ['chat_room', 'profile']]
