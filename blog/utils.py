from .models import Post, Comment
from django.shortcuts import get_object_or_404
from django.db.models import Prefetch

# helper functions


def get_post(username, slug):
    post = get_object_or_404(Post, author__username=username, slug=slug)
    return post


def get_post_with_comments(username, slug):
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
    return post


def get_comment(username, slug, cpk):
    comment = get_object_or_404(
        Comment,
        id=cpk,
        writer__username=username,
        article__slug=slug
    )
    return comment