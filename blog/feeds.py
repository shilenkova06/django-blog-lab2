from django.contrib.syndication.views import Feed
from django.urls import reverse
from .models import Post


class LatestPostsFeed(Feed):
    title = "Мой блог"
    link = "/blog/"
    description = "Последние посты блога"

    def items(self):
        return Post.objects.filter(status='published')[:5]

    def item_title(self, item):
        return item.title

    def item_description(self, item):
        return item.body

    def item_link(self, item):
        return reverse('blog:post_detail', args=[
            item.publish.year,
            item.publish.month,
            item.publish.day,
            item.slug,
        ])
