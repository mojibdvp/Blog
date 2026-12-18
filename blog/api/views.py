from blog.models import Post
from blog.utils import get_post
from .serializers import PostSerializer
from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django.http import HttpResponseForbidden


@api_view(["GET", "POST", "DELETE", "PATCH", "PUT"])
@permission_classes([IsAuthenticatedOrReadOnly])
def api_blog_detail(request, username, slug):
    post = get_post(username, slug)
    if request.method == "GET":
        serialized = PostSerializer(post)
        return Response(serialized.data)
    
    elif request.user != post.author:
        return Response(status=status.HTTP_403_FORBIDDEN)
    
    elif request.method == "PUT":
        serialized = PostSerializer(instance=post, data=request.data, partial=False)
        if serialized.is_valid():
            serialized.save()
            return Response(serialized.data, status=status.HTTP_200_OK)
        return Response(serialized.errors, status=status.HTTP_400_BAD_REQUEST)
        
    elif request.method == "PATCH":
        serialized = PostSerializer(instance=post, data=request.data, partial=True)
        if serialized.is_valid():
            serialized.save()
            return Response(serialized.data, status=status.HTTP_200_OK)
        return Response(serialized.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == "DELETE":
        post.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

@api_view(["GET", "POST"])
@permission_classes([IsAuthenticatedOrReadOnly])
def api_blog_list_view(request, format=None):
    if request.method == "GET":
        blogs = Post.objects.all()
        serialized = PostSerializer(blogs, many=True)
        return Response(serialized.data)

    elif request.method == "POST":
        serialized = PostSerializer(data=request.data)
        if serialized.is_valid():
            serialized.save(author=request.user)
            return Response(serialized.data, status=status.HTTP_201_CREATED)
        return Response(serialized.errors, status=status.HTTP_400_BAD_REQUEST)