from dataclasses import dataclass
from functools import lru_cache

import jwt
from django.conf import settings
from drf_spectacular.extensions import OpenApiAuthenticationExtension
from rest_framework import authentication, exceptions


@dataclass(frozen=True)
class TokenUser:
    id: str
    username: str | None = None
    roles: tuple[str, ...] = ("user",)
    is_authenticated: bool = True


@lru_cache(maxsize=1)
def jwks_client():
    return jwt.PyJWKClient(settings.JWT_JWKS_URL, timeout=3)  # Guarda las claves en caché.


def decode(token):
    key = settings.JWT_PUBLIC_KEY or jwks_client().get_signing_key_from_jwt(token).key
    return jwt.decode(
        token, key, algorithms=["RS256"], issuer="buks-auth", audience="buks", leeway=10,
        options={"require": ["sub", "username", "roles", "iss", "aud", "iat", "exp"]},
    )


class BearerAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        header = authentication.get_authorization_header(request).decode("latin-1")
        if not header:
            return None
        scheme, _, token = header.partition(" ")
        if scheme != "Bearer":
            raise exceptions.AuthenticationFailed("Usa 'Authorization: Bearer <token>'.")
        if settings.ALLOW_DUMMY_TOKEN and token.startswith("dummy-"):
            return TokenUser(id=token.removeprefix("dummy-")), token
        try:
            claims = decode(token)
        except (jwt.PyJWTError, ValueError) as exc:  # ValueError: el JWKS no devuelve JSON.
            raise exceptions.AuthenticationFailed("El token no es válido o ha caducado.") from exc
        return TokenUser(claims["sub"], claims["username"], tuple(claims["roles"])), token

    def authenticate_header(self, request):
        return "Bearer"  # Sin esto, DRF responde 403 en vez de 401.


class BearerAuthenticationScheme(OpenApiAuthenticationExtension):
    """Explica a drf-spectacular cómo documentar BearerAuthentication en OpenAPI."""

    target_class = "buddy_reads.auth.BearerAuthentication"
    name = "BearerAuth"

    def get_security_definition(self, auto_schema):
        return {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
