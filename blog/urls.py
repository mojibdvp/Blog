from django.urls import path
from . import views

urlpatterns = [
    #path('', views.BlogListView.as_view(), name="blog_list"),
    #path('<int:pk>/', views.BlogListDetailView.as_view(), name="blog_detail"),
    #path('new/', views.CreateNewBlogView.as_view(), name="new_blog"),
    #path('<int:pk>/edit/', views.UpdateBlogView.as_view(), name="update_blog"),
    #path('<int:pk>/delete/', views.DeleteBlogView.as_view(), name="delete_blog"),
    
    # api part
    path('api/', views.api_blog_list_view, name="api_blog_list"),
    path('api/<username>/<slug:slug>/', views.api_blog_detail, name="api_blog_detail"),

    # blog part
    path('', views.blog_list_view, name="blog_list"),
    path('<username>/<slug:slug>/', views.blog_detail, name="blog_detail"),
    path('new/', views.create_new_blog_view, name="new_blog"),
    path('create/', views.create_new_blog, name="create_blog"),
    path('<username>/<slug:slug>/edit/', views.update_blog_view, name="update_blog"),
    path('<username>/<slug:slug>/save-edit/', views.update_blog, name="save_updated_blog"),
    path('<username>/<slug:slug>/delete/', views.delete_blog_view, name="delete_blog"),
    path('<username>/<slug:slug>/commit-delete/', views.delete_blog, name="commit_delete_blog"),
    path('<username>/', views.general_profile_view, name="blog_general_profile"),
    path('<username>/<slug:slug>/like/', views.like_blog_view, name="like_blog"),

    # comment part
    path('<username>/<slug:slug>/comment/', views.create_comment_view, name="create_comment"),
    path('<username>/<slug:slug>/comments/<int:cpk>/edit/', views.edit_comment_view, name="comment_edit"),
    path('<username>/<slug:slug>/comments/<int:cpk>/commit-edit/', views.edit_comment, name="commit_comment_edit"),
    path('<username>/<slug:slug>/comments/<int:cpk>/delete/', views.delete_comment_view, name="comment_delete"),
    path('<username>/<slug:slug>/comments/<int:cpk>/commit-delete/', views.commit_delete_account, name="commit_comment_delete"),
    
    
]