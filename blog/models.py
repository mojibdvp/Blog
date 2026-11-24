from django.db import models
from django.urls import reverse
from django.conf import settings
# Create your models here.


class Post(models.Model):
    title = models.CharField(max_length=255)
    structure = models.TextField()
    date = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    likes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='likes')
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        #return reverse('blog_detail', kwargs={'pk': self.pk})
        return reverse('blog_detail', args=[str(self.id)])
    
    
class Comment(models.Model):
    article = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments")
    comment = models.TextField()
    writer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    time = models.DateTimeField(auto_now_add=True)
    
    
    def __str__(self):
        return str(self.writer)

    def get_absolute_url(self):
        return reverse('blog_list')
    

