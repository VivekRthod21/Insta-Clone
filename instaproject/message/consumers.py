# # chat/consumers.py

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import sync_to_async
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Message
from django.core.cache import cache
User = get_user_model()

PRESENCE_TTL = 60  # seconds


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.other_user_id = self.scope['url_route']['kwargs']['room_name']  # user ID
        self.me = self.scope['user']

        print(f"[CONNECT] Me: {self.me}, Other ID: {self.other_user_id}")

        if not self.me.is_authenticated:
            print("[CONNECT] Unauthorized, closing socket")
            await self.close()
            return

        # Build consistent room name based on user IDs
        ids = sorted([str(self.me.id), str(self.other_user_id)])
        self.room_group_name = f"chat_{ids[0]}_{ids[1]}"

        print(f"[CONNECT] Room Group: {self.room_group_name}")
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

         # add to presence and broadcast
        await sync_to_async(self._presence_add)()
        await self._broadcast_presence()
        

    async def disconnect(self, close_code):
        print(f"[DISCONNECT] Code: {close_code}")
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)
        await sync_to_async(self._presence_remove)()
        await self._broadcast_presence()



    async def receive(self, text_data):
        print(f"[RECEIVE] Raw: {text_data}")
        try:
            data = json.loads(text_data)
            message_text = data.get("message", "").strip()

            if not message_text:
                print("[RECEIVE] Empty message, ignored")
                return

            # find receiver by ID
            try:
                other = await sync_to_async(User.objects.get)(id=self.other_user_id)
            except User.DoesNotExist:
                print("[RECEIVE] Receiver not found")
                return
            
            from message.models import Block  # Imported here
             # find receiver
            other = await sync_to_async(User.objects.get)(id=self.other_user_id)

            # check if blocked (either way)
            is_blocked = await sync_to_async(
                Block.objects.filter(
                    blocker=other, blocked=self.me
                ).exists
            )() or await sync_to_async(
                Block.objects.filter(
                    blocker=self.me, blocked=other
                ).exists
            )()

            if is_blocked:
                print("[BLOCKED] Message not delivered because of block")
                return
          

            # save message
            msg = await sync_to_async(Message.objects.create)(
                sender=self.me, receiver=other, content=message_text, timestamp=timezone.now()
            )

            payload = {
                "id": msg.id,
                "sender": self.me.id,
                "sender_username": self.me.username,
                "receiver": other.id,
                "receiver_username": other.username,
                "message": msg.content,
                "timestamp": msg.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                "date": msg.timestamp.strftime("%B %d, %Y"),
                "is_blocked": is_blocked
                
            }

            print(f"[BROADCAST] Payload: {payload}")
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "chat_message",
                    "payload": payload,
                }
            )



        except Exception as e:
            print("[ERROR] Exception in receive:", e)

    async def chat_message(self, event):
        payload = event["payload"]
         # Send the payload once (no need to send it twice)
        await self.send(text_data=json.dumps({"type": "message", **payload}))
        print(f"[SEND] Payload to WS: {payload}")



    # ---------- presence helpers ----------

    def _presence_key(self):
        return f"presence:{self.room_group_name}"

    def _presence_add(self):
        key = self._presence_key()
        users = cache.get(key, set())
        users.add(self.me.id)
        cache.set(key, users, PRESENCE_TTL)

    def _presence_remove(self):
        key = self._presence_key()
        users = cache.get(key, set())
        users.discard(self.me.id)
        cache.set(key, users, PRESENCE_TTL)

    async def _broadcast_presence(self):
        key = self._presence_key()
        users = await sync_to_async(cache.get)(key, set())
        # refresh TTL to keep the set alive while the room is active
        await sync_to_async(cache.set)(key, users, PRESENCE_TTL)
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat.presence",
                "online_user_ids": list(users),
            }
        )

    async def chat_presence(self, event):
        await self.send(text_data=json.dumps({
            "type": "presence",
            "online_user_ids": event["online_user_ids"],
        }))
