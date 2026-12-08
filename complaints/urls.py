from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("submit/", views.submit, name="submit"),
    path("my/", views.my_complaints, name="my_complaints"),
    path("track/", views.track, name="track"),
    path("complaint/<int:pk>/", views.detail, name="detail"),
    path("dashboard/", views.officer_dashboard, name="dashboard"),
    path("analytics/", views.analytics, name="analytics"),
]