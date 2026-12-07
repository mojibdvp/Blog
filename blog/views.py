from django.shortcuts import render, redirect
from django.http import (
    HttpResponseRedirect,
    HttpResponseForbidden,
    JsonResponse,
)
from .models import Post
from .forms import CommentForm, PostForm
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.contrib import messages
from .utils import get_post, get_post_with_comments, get_comment
from django.views.decorators.http import (
    require_POST,
    require_GET
)
from .api.serializers import PostSerializer
from rest_framework.response import Response
from rest_framework.decorators import api_view

# Create your views here.


@require_GET
def blog_list_view(request):
    blogs = Post.objects.select_related('author').filter(title__icontains=request.GET.get("search" , '')).order_by("-id")
    paginator = Paginator(blogs, 3)
    query_params = request.GET.copy()
    query_params.pop("page", None)
    search = query_params.urlencode()
    page_number = request.GET.get("page")
    page_blogs = paginator.get_page(page_number)
    context = {
        "Blogs": page_blogs,
        "search": search,
    }    
    
    return render(request, "blog/blog_list.html", context)


@api_view(["GET",])
def api_blog_list_view(request, format=None):
    blogs = Post.objects.all()
    serialized = PostSerializer(blogs, many=True)
    return Response(serialized.data)


@require_GET
def blog_detail(request, username, slug):
    post = get_post_with_comments(username, slug)

    did_user_liked = False
    if request.user.is_authenticated and post.likes.contains(request.user):
        did_user_liked = True
    
    form = CommentForm()
        
    context = {
        "post": post,
        "form": form,
        "did_user_liked": did_user_liked,
    }

    return render(request, "blog/detail.html", context)


@api_view(["GET",])
def api_blog_detail(request, username, slug):
    post = get_post(username, slug)
    serialized = PostSerializer(post)
    return Response(serialized.data)


@login_required
@require_POST
def create_comment_view(request, username, slug):
    post = get_post(username, slug)

    form = CommentForm(request.POST)

    if form.is_valid():
        obj = form.save(commit=False)
        obj.article = post
        obj.writer = request.user
        obj.save()
        messages.success(request, "Comment added successfully.")
        return redirect("blog_detail", username, slug)

    return HttpResponseRedirect("/blog/blog_detail/")


@login_required
@require_POST
def like_blog_view(request, username, slug):
    post = get_post(username, slug)
    if post.likes.contains(request.user):
        post.likes.remove(request.user)
        messages.success(request, "You have Unliked the post successfully")
    else:
        post.likes.add(request.user)
        messages.success(request, "You have liked the post successfully")
    return redirect("blog_detail", username=username, slug=slug)


@login_required
@require_GET
def create_new_blog_view(request):
    
    form = PostForm()
    context = {
        "form": form,
    }
    return render(request, "blog/new_blog.html", context)


@login_required
@require_POST
def create_new_blog(request):
    form = PostForm(request.POST)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        messages.success(request, "Blog created successfully.")
        return redirect("blog_list")
    else:
        return redirect("new_blog")

@login_required
@require_GET
def update_blog_view(request, username, slug):
    post = get_post(username, slug)
    if post.author == request.user: 
        form = PostForm(instance=post)

        return render(request, "blog/update.html", {"form": form, "post": post}) 
    return HttpResponseForbidden()


@login_required
@require_POST
def update_blog(request, username, slug):
    post = get_post(username, slug)
    if request.user == post.author:
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "Blog updated successfully.")
        return redirect("blog_detail", username=username, slug=slug)
    return HttpResponseForbidden()


@login_required
@require_GET
def delete_blog_view(request, username, slug):
    obj = get_post(username, slug)
    if obj.author == request.user:
        return render(request, "blog/delete.html", {"post": obj})
    return HttpResponseForbidden()


@login_required
@require_POST
def delete_blog(request, username, slug):
    post = get_post(username, slug)
    if request.user == post.author: 
        post.delete()
        messages.success(request, "Blog deleted successfully.")
        return redirect("blog_list")
    return HttpResponseForbidden()


@login_required
@require_GET
def edit_comment_view(request, username, slug, cpk):
    comment = get_comment(username, slug, cpk)
    
    if request.user != comment.writer:
        return HttpResponseForbidden()
    form = CommentForm(instance=comment)
    return render(request, "blog/comment_edit.html", {"form": form, "comment": comment})


@login_required
@require_POST
def edit_comment(request, username, slug, cpk):
    comment = get_comment(username, slug, cpk)
    if request.user == comment.writer:
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            messages.success(request, "Comment updated successfully.")
            return redirect("blog_detail", username=username, slug=slug)
        return redirect("blog_detail", username, slug)
    return HttpResponseForbidden()

@login_required
@require_GET
def delete_comment_view(request, username, slug, cpk):
    comment = get_comment(request.user, slug, cpk)

    if request.user != comment.writer:
        return HttpResponseForbidden()

    return render(request, "blog/comment_delete.html", {"comment": comment})


@login_required
@require_POST
def commit_delete_account(request, username, slug, cpk):
    comment = get_comment(username, slug, cpk)
    if request.user != comment.writer:
        return HttpResponseForbidden()
    comment.delete()
    messages.success(request, "Comment deleted successfully.")
    return redirect("blog_detail", username=username, slug=slug)

@require_GET
def general_profile_view(request, username):
    return redirect(f'/accounts/profile/{username}/')
