import json
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth.models import User
from .models import Message
from accounts.models import Profile
from asgiref.sync import sync_to_async
from django.utils import timezone


class ChatConsumer(AsyncWebsocketConsumer):

    async def connect(self):

        self.user = self.scope["user"]
        self.receiver = self.scope["url_route"]["kwargs"]["username"]

        self.room_name = f"{self.user}_{self.receiver}"

        await self.channel_layer.group_add(
            self.room_name,
            self.channel_name
        )

        await self.set_online()

        await self.accept()

    async def disconnect(self, close_code):

        await self.set_offline()

        await self.channel_layer.group_discard(
            self.room_name,
            self.channel_name
        )

    async def receive(self, text_data):

        data = json.loads(text_data)

        message = data.get("message")
        typing = data.get("typing")

        receiver_user = await sync_to_async(User.objects.get)(
            username=self.receiver
        )

        if typing:

            await self.channel_layer.group_send(
                self.room_name,
                {
                    "type": "typing_status",
                    "user": self.user.username
                }
            )

        else:

            await sync_to_async(Message.objects.create)(
                sender=self.user,
                receiver=receiver_user,
                message=message
            )

            await self.channel_layer.group_send(
                self.room_name,
                {
                    "type": "chat_message",
                    "message": message,
                    "sender": self.user.username
                }
            )

    async def chat_message(self, event):

        await self.send(
            text_data=json.dumps({
                "message": event["message"],
                "sender": event["sender"]
            })
        )

    async def typing_status(self, event):

        await self.send(
            text_data=json.dumps({
                "typing": event["user"] + " is typing..."
            })
        )

    async def set_online(self):

        profile = await sync_to_async(Profile.objects.get)(
            user=self.user
        )

        profile.online = True
        profile.save()

    async def set_offline(self):

        profile = await sync_to_async(Profile.objects.get)(
            user=self.user
        )

        profile.online = False
        profile.last_seen = timezone.now()
        profile.save()