from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from . import views

urlpatterns = [
    path("", views.board, name="board"),
    path(
        "login/",
        LoginView.as_view(template_name="municipal/login.html", redirect_authenticated_user=True),
        name="login",
    ),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("requests/<int:pk>/status/", views.change_status, name="change_status"),
]
