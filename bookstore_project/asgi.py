import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from store.middleware import JWTAuthMiddlewareStack
import store.routing

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookstore_project.settings')

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": JWTAuthMiddlewareStack(
        URLRouter(
            store.routing.websocket_urlpatterns
        )
    ),
})
