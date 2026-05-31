from django.shortcuts import render

# Create your views here.
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from django.contrib.auth.models import User

from .models import Message


@login_required
def chat_room(request, username):

    users = User.objects.exclude(id=request.user.id)

    receiver = User.objects.get(username=username)

    messages = Message.objects.filter(
        sender__in=[request.user, receiver],
        receiver__in=[request.user, receiver]
    ).order_by("timestamp")

    return render(request, "chat/room.html", {
        "users": users,
        "receiver": receiver,
        "messages": messages
    })



@login_required
def chat_home(request):

    return render(request, "chat/home.html")
