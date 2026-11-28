from django.contrib import admin
from .models import Post, Comment
# Register your models here.

class CommentInline(admin.StackedInline):
    model = Comment
    extra = 0
    

class ArticleAdmin(admin.ModelAdmin):
    inlines = [CommentInline]
    prepopulated_fields = {'slug': ('title',)}
    

admin.site.register(Post, ArticleAdmin)
admin.site.register(Comment)