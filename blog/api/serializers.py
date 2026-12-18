from rest_framework import serializers
from blog.models import Post


class PostSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ["title", "structure", "date", "author", "likes", "slug"]
        read_only_fields = ["date", "author", "likes", "slug"]

