from django.views import generic
from .models import Post
from ..crown.utils import FacebookUtils


class PostList(generic.ListView):
    queryset = Post.objects.filter(status=1).order_by('-created_on')
    template_name = 'blog/index.html'

    def get_context_data(self, **kwargs):
        context = super(PostList, self).get_context_data(**kwargs)
        context['latest_posts'] = Post.objects.filter(status=1).order_by('-created_on').all()[:3]
        return context


class PostDetail(generic.DetailView):
    model = Post
    template_name = 'blog/blog.html'

    def get_context_data(self, **kwargs):
        context = super(PostDetail, self).get_context_data(**kwargs)
        context['post_list'] = Post.objects.filter(status=1).order_by('-created_on').all()
        return context
