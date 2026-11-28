from django.db import models
from django.urls import reverse
from django.conf import settings
from django.utils.text import slugify
# Create your models here.


class Post(models.Model):
    title = models.CharField(max_length=255)
    structure = models.TextField()
    date = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    likes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='likes')
    slug = models.SlugField(max_length=255, blank=True)
    
    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)
            slug = base
            n = 2
            while Post.objects.filter(author=self.author, slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.slug = slug
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        #return reverse('blog_detail', kwargs={'pk': self.pk})
        return reverse('blog_detail', kwargs={'username': self.author.username, 'slug':self.slug})
    
    
class Comment(models.Model):
    article = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments")
    comment = models.TextField()
    writer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    time = models.DateTimeField(auto_now_add=True)
    
    
    def __str__(self):
        return str(self.writer)

    def get_absolute_url(self):
        return reverse('blog_list')
    

