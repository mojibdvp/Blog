from django.urls import path
from . import views

urlpatterns = [
    #path('', views.BlogListView.as_view(), name="blog_list"),
    #path('<int:pk>/', views.BlogListDetailView.as_view(), name="blog_detail"),
    #path('new/', views.CreateNewBlogView.as_view(), name="new_blog"),
    #path('<int:pk>/edit/', views.UpdateBlogView.as_view(), name="update_blog"),
    #path('<int:pk>/delete/', views.DeleteBlogView.as_view(), name="delete_blog"),
    
    path('<username>/<slug:slug>/', views.blog_detail, name="blog_detail"),
    path('', views.blog_list_view, name="blog_list"),
    path('new/', views.create_new_blog_view, name="new_blog"),
    path('<username>/<slug:slug>/edit/', views.update_blog_view, name="update_blog"),
    path('<username>/<slug:slug>/delete/', views.delete_blog_view, name="delete_blog"),
    path('<username>/<slug:slug>/comments/<int:cpk>/edit/', views.edit_comment_view, name="comment_edit"),
    path('<username>/<slug:slug>/comments/<int:cpk>/delete/', views.delete_comment_view, name="comment_delete"),
    path('<username>/<slug:slug>/like/', views.like_blog_view, name="like_blog"),
    path('<username>/', views.general_profile_view, name="blog_general_profile"),
    
]