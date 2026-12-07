from blog.models import Post
from blog.utils import get_post
from .serializers import PostSerializer
from rest_framework.response import Response
from rest_framework.decorators import api_view 


@api_view(["GET",])
def api_blog_detail(request, username, slug):
    post = get_post(username, slug)
    serialized = PostSerializer(post)
    return Response(serialized.data)


@api_view(["GET",])
def api_blog_list_view(request, format=None):
    blogs = Post.objects.all()
    serialized = PostSerializer(blogs, many=True)
    return Response(serialized.data)