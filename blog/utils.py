from .models import Post, Comment
from django.shortcuts import get_object_or_404
from django.db.models import Prefetch
from django.http import Http404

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
    comment = (
        Comment.objects
        .select_related('article__author', 'writer')
        .filter(article__author__username=username, article__slug=slug, id=cpk)
        .first()          
    )
    if comment is None:
        raise Http404
    return comment