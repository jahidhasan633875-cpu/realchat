from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):

    user = models.OneToOneField(User, on_delete=models.CASCADE)

    avatar = models.ImageField(upload_to="avatars/", default="avatars/default.png")

    status = models.CharField(max_length=100, default="Hey there! I am using WhatsApp")

    online = models.BooleanField(default=False)

    last_seen = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.user.username