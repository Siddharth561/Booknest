import json
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth.models import AnonymousUser


class OrderConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        """
        Accept the WebSocket only if the user is authenticated via JWT.
        The JWTAuthMiddleware (in store/middleware.py) populates scope['user']
        from the ?token= query parameter before this method is called.
        Connect via:  ws://localhost:8000/ws/orders/?token=<your_jwt_token>
        """
        user = self.scope.get("user")

        # Reject anonymous / unauthenticated connections
        if not user or isinstance(user, AnonymousUser) or not user.is_authenticated:
            await self.close(code=4003)  # 4003 = forbidden
            return

        self.group_name = f'order_updates'  # or per-user: f'orders_{user.id}'

        # Join the channel group
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Leave group (guard against disconnect before group_name is set)
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(
                self.group_name,
                self.channel_name
            )

    async def receive(self, text_data):
        """Receive a message from the WebSocket and broadcast it to the group."""
        text_data_json = json.loads(text_data)
        message = text_data_json.get('message', '')

        await self.channel_layer.group_send(
            self.group_name,
            {
                'type': 'order_message',
                'message': message
            }
        )

    async def order_message(self, event):
        """Receive a message from the channel group and forward it to the WebSocket."""
        await self.send(text_data=json.dumps({
            'message': event['message']
        }))
