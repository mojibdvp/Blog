from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseRedirect, HttpResponseForbidden, HttpResponseNotAllowed
from .models import Post, Comment
from .forms import CommentForm, PostForm
from django.contrib.auth.decorators import login_required

# Create your views here.
'''class BlogListView(ListView):
    model = Post
    template_name = "blog/blog_list.html"
    context_object_name = "Blogs"
'''


def blog_list_view(request):
    blogs = Post.objects.all()
    context = {
        "Blogs": blogs,
    }
    
    return render(request, "blog/blog_list.html", context)


''' class BlogListDetailView(FormMixin, DetailView):
    model = Post
    template_name = 'blog/detail.html'
    context_object_name = 'BlogDetail'
    form_class = CommentForm
    
    def get_success_url(self):
        return reverse("blog_detail", kwargs={"pk": self.object.id})
    
    def get_context_data(self, **kwargs):
        context = super(BlogListDetailView, self).get_context_data(**kwargs)
        #context['form'] = CommentForm(initial={'article':self.object, 'writer':self.request.user})
        context.setdefault('form', self.get_form())
        return context
    
    def post(self, *args, **kwargs):
        self.object = self.get_object()
        form = self.get_form()
        if form.is_valid():
            return self.form_valid(form)
        else:
            context = self.get_context_data()
            context['form'] = form
            return self.render_to_response(context)
        
    def form_valid(self, form):
        comment = form.save(commit=False)
        comment.article = self.object
        comment.writer = self.request.user
        comment.save()
        return super(BlogListDetailView, self).form_valid(form)
'''


def blog_detail(request, pk):
    post = get_object_or_404(Post, id=pk)
    form = CommentForm()
    if request.method == "POST":
        if request.user.is_authenticated:
            form = CommentForm(request.POST)
            if form.is_valid():
                obj = form.save(commit=False)
                obj.article = post
                obj.writer = request.user
                obj.save()
                return HttpResponseRedirect(request.path_info)
        else:
            return HttpResponseRedirect("/accounts/login/")
    else:
        form = CommentForm()
            
    context = {
        "BlogDetail": post,
        "form": form
    }
    
    return render(request, "blog/detail.html", context)


'''class CreateNewBlogView(LoginRequiredMixin, CreateView):
    model = Post
    template_name = "blog/new_blog.html"
    fields = ['title', 'structure',]
    
    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)'''

@login_required
def create_new_blog_view(request):
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect("blog_list")
    else:
        form = PostForm()
    
    context = {
        "form": form,
    }
    
    return render(request, "blog/new_blog.html", context)
    


'''class UpdateBlogView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Post
    template_name = "blog/update.html"
    fields = ['title', 'structure']
    
    def test_func(self):
            obj = self.get_object()
            return obj.author == self.request.user'''

@login_required
def update_blog_view(request, pk):
    post = get_object_or_404(Post, id=pk)
    if post.author == request.user: 
        form = PostForm(request.POST or None, instance=post)
        if request.method == "POST":
            if form.is_valid():
                form.save()
                return redirect("blog_detail", pk)
        return render(request, "blog/update.html", {"form": form}) 
    return HttpResponseForbidden()


'''class DeleteBlogView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):

    model = Post
    template_name = "blog/delete.html"
    success_url = reverse_lazy("blog_list")
    
    def test_func(self):
        obj = self.get_object()
        return obj.author == self.request.user'''        

@login_required
def delete_blog_view(request, pk):
    obj = get_object_or_404(Post, id=pk)
    if obj.author == request.user:
        if request.method == "POST":
            obj.delete()
            return redirect("blog_list")
        return render(request, "blog/delete.html")
    return HttpResponseForbidden()


@login_required
def edit_comment_view(request, cpk, pk):
    comment = get_object_or_404(Comment, id=cpk, article_id=pk)
    
    if request.user != comment.writer:
        return HttpResponseForbidden()
    
    form = CommentForm(request.POST or None, instance=comment)
    
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("blog_detail", pk)
    return render(request, "blog/comment_edit.html", {"form": form})


@login_required
def delete_comment_view(request, cpk, pk):
    comment = get_object_or_404(Comment, id=cpk, article_id=pk)

    if request.user != comment.writer:
        return HttpResponseForbidden()

    if request.method == "GET":
        return render(request, "blog/comment_delete.html", {"comment": comment})

    if request.method == "POST":
        comment.delete()
        return redirect("blog_detail", pk=pk)

    return HttpResponseNotAllowed(["GET", "POST"])


