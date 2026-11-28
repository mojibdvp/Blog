from django.shortcuts import render, get_object_or_404, redirect
from django.http import (
    HttpResponseRedirect,
    HttpResponseForbidden,
    HttpResponseNotAllowed,
)
from .models import Post, Comment
from .forms import CommentForm, PostForm
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Prefetch
from django.contrib import messages

# Create your views here.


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


def blog_detail(request, username, slug):
    post = get_object_or_404(
        Post.objects.prefetch_related(
            Prefetch(
                'comments',
                queryset=Comment.objects.select_related('writer'),
            ),
        ),
        author__username=username,
        slug=slug
        
    )

    did_user_liked = False
    if request.user.is_authenticated and post.likes.contains(request.user):
        did_user_liked = True
    
    form = CommentForm()

    if request.method == "POST":
        if request.user.is_authenticated:
            form = CommentForm(request.POST)

            if form.is_valid():
                obj = form.save(commit=False)
                obj.article = post
                obj.writer = request.user
                obj.save()
                messages.success(request, "Comment added successfully.")
                return HttpResponseRedirect(request.path_info)

        else:
            return HttpResponseRedirect("/accounts/login/")
        
    context = {
        "post": post,
        "form": form,
        "did_user_liked": did_user_liked,
    }

    return render(request, "blog/detail.html", context)

@login_required
def like_blog_view(request, username, slug):
    post = get_object_or_404(Post, author__username=username, slug=slug)
    if post.likes.contains(request.user):
        post.likes.remove(request.user)
        messages.success(request, "You have Unliked the post successfully")
    else:
        post.likes.add(request.user)
        messages.success(request, "You have liked the post successfully")
    return redirect("blog_detail", username=username, slug=slug)


@login_required
def create_new_blog_view(request):
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, "Blog created successfully.")
            return redirect("blog_list")
    else:
        form = PostForm()
    
    context = {
        "form": form,
    }
    
    return render(request, "blog/new_blog.html", context)


@login_required
def update_blog_view(request, username, slug):
    post = get_object_or_404(Post, author__username=username, slug=slug)
    if post.author == request.user: 
        form = PostForm(request.POST or None, instance=post)
        if request.method == "POST":
            if form.is_valid():
                form.save()
                messages.success(request, "Blog updated successfully.")
                return redirect("blog_detail", username=username, slug=slug)
        return render(request, "blog/update.html", {"form": form}) 
    return HttpResponseForbidden()


@login_required
def delete_blog_view(request, username, slug):
    obj = get_object_or_404(Post, author__username=username, slug=slug)
    if obj.author == request.user:
        if request.method == "POST":
            obj.delete()
            messages.success(request, "Blog deleted successfully.")
            return redirect("blog_list")
        return render(request, "blog/delete.html")
    return HttpResponseForbidden()


@login_required
def edit_comment_view(request, cpk, username, slug):
    comment = get_object_or_404(Comment, id=cpk, article__author__username=username, article__slug=slug)
    
    if request.user != comment.writer:
        return HttpResponseForbidden()
    
    form = CommentForm(request.POST or None, instance=comment)
    
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Comment updated successfully.")
        return redirect("blog_detail", username=username, slug=slug)
    return render(request, "blog/comment_edit.html", {"form": form})


@login_required
def delete_comment_view(request, cpk, username, slug):
    comment = get_object_or_404(Comment, id=cpk, article__author__username=username, article__slug=slug)

    if request.user != comment.writer:
        return HttpResponseForbidden()

    if request.method == "GET":
        return render(request, "blog/comment_delete.html", {"comment": comment})

    if request.method == "POST":
        comment.delete()
        messages.success(request, "Comment deleted successfully.")
        return redirect("blog_detail", username=username, slug=slug)

    return HttpResponseNotAllowed(["GET", "POST"])

def general_profile_view(request, username):
    return redirect(f'/accounts/profile/{username}/')
