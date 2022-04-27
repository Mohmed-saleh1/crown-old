from django.db import models
from django.contrib.auth.models import User
from ckeditor_uploader.fields import RichTextUploadingField

from apps.blog.utils_image import validate_image

STATUS = (
    (0, "Draft"),
    (1, "Publish")
)


class Post(models.Model):
    title_en = models.CharField(max_length=200)
    title_ar = models.CharField(max_length=200)

    slug = models.SlugField(max_length=200, unique=True)
    thumbnail = models.ImageField(upload_to='media/uploads/images', blank=False, null=False,
                                  validators=[validate_image])

    author_en = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blog_posts_en')
    author_ar = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blog_posts_ar')

    description_en = models.TextField()
    description_ar = models.TextField()

    content_en = RichTextUploadingField(blank=True)
    content_ar = RichTextUploadingField(blank=True)

    status = models.IntegerField(choices=STATUS, default=0)

    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_on']

    def __str__(self):
        return self.slug
