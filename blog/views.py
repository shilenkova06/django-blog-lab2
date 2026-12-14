from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from .models import Post
from .forms import CommentForm


def post_list(request):
    posts = Post.objects.filter(status='published')
    paginator = Paginator(posts, 3)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    return render(request, 'blog/post/list.html', {'page_obj': page_obj})


def post_detail(request, year, month, day, post):
    post = get_object_or_404(
        Post,
        slug=post,
        status='published',
        publish__year=year,
        publish__month=month,
        publish__day=day,
    )
    comments = post.comments.filter(active=True)
    new_comment = None
    if request.method == 'POST':
        comment_form = CommentForm(data=request.POST)
        if comment_form.is_valid():
            new_comment = comment_form.save(commit=False)
            new_comment.post = post
            new_comment.save()
    else:
        comment_form = CommentForm()
    return render(request, 'blog/post/detail.html', {
        'post': post,
        'comments': comments,
        'new_comment': new_comment,
        'comment_form': comment_form,
    })


def post_search(request):
    query = request.GET.get('query', '')
    results = []
    if query:
        q = query.lower()
        results = [
            post for post in Post.objects.filter(status='published')
            if q in post.title.lower() or q in post.body.lower()
        ]
    return render(request, 'blog/post/search.html', {
        'query': query,
        'results': results,
    })
