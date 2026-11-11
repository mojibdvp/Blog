from django.shortcuts import render, get_object_or_404
from django.views import generic
from .forms import CustomUserCreationForm
from .models import CustomUser
from django.urls import reverse_lazy
from blog.models import Post, Comment
# Create your views here.


class AccountsView(generic.TemplateView):
    template_name = 'registration/accounts.html'
    

class RegisterView(generic.CreateView):
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'registration/register.html'


def general_profile_view(request, username):
    requested_user = get_object_or_404(CustomUser, username=username)
    posts = Post.objects.filter(author=requested_user)
    comments = Comment.objects.filter(writer=requested_user)
    context = {
        "profile_user": requested_user,
        "posts": posts,
        "comments": comments,
    }
    return render(request, "registration/general_profiles.html", context)
