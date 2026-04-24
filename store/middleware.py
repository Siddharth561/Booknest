"""
JWT WebSocket Middleware for Django Channels.

Reads the JWT token from the WebSocket query string:
    ws://localhost:8000/ws/orders/?token=<your_jwt_token>

Authenticates the user and attaches the user object to the scope,
just like AuthMiddlewareStack does for session-based auth.
"""

from urllib.parse import parse_qs
from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser
from rest_framework_simplejwt.tokens import UntypedToken
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.contrib.auth import get_user_model

User = get_user_model()


@database_sync_to_async
def get_user_from_token(token_key):
    """Validate the JWT token and return the corresponding user."""
    try:
        # Validate the token
        UntypedToken(token_key)

        # Decode and fetch the user
        jwt_auth = JWTAuthentication()
        validated_token = jwt_auth.get_validated_token(token_key)
        user = jwt_auth.get_user(validated_token)
        return user
    except (InvalidToken, TokenError, User.DoesNotExist):
        return AnonymousUser()


class JWTAuthMiddleware:
    """
    Custom middleware that authenticates WebSocket connections using JWT tokens
    passed as a query-string parameter: ?token=<jwt>
    """

    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        # Parse the query string
        query_string = scope.get("query_string", b"").decode("utf-8")
        params = parse_qs(query_string)
        token_list = params.get("token", [])

        if token_list:
            token = token_list[0]
            scope["user"] = await get_user_from_token(token)
        else:
            scope["user"] = AnonymousUser()

        return await self.inner(scope, receive, send)


def JWTAuthMiddlewareStack(inner):
    """
    Convenience wrapper — drop-in replacement for AuthMiddlewareStack
    that uses JWT instead of session cookies.
    """
    return JWTAuthMiddleware(inner)
