from django.urls import path
from blog import views
from rest_framework.urlpatterns import format_suffix_patterns 

urlpatterns = [
    path('', views.api_blog_list_view, name="api_blog_list"),
    path('<username>/<slug:slug>/', views.api_blog_detail, name="api_blog_detail"),
]

urlpatterns = format_suffix_patterns(urlpatterns)