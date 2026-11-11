from django.urls import path
from . import views


urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('', views.AccountsView.as_view(), name='accounts'),
    path('profile/<username>/', views.general_profile_view, name='general_profile'),
]