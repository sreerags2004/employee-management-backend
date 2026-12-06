from datetime import datetime, timedelta, timezone
import jwt
from django.conf import settings
from ninja.security import HttpBearer
from users.models import CustomUser


def create_tokens_for_user(user: CustomUser) -> dict:
    now = datetime.now(timezone.utc)
    access_payload = {
        'user_id': user.id,
        'username': user.username,
        'user_type': user.user_type,
        'is_superuser': user.is_superuser,
        'type': 'access',
        'exp': now + timedelta(minutes=settings.JWT_ACCESS_TOKEN_LIFETIME_MINUTES),
        'iat': now,
    }
    refresh_payload = {
        'user_id': user.id,
        'type': 'refresh',
        'exp': now + timedelta(days=settings.JWT_REFRESH_TOKEN_LIFETIME_DAYS),
        'iat': now,
    }
    access_token = jwt.encode(access_payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    refresh_token = jwt.encode(refresh_payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return {
        'access': access_token,
        'refresh': refresh_token,
    }


def decode_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    except jwt.PyJWTError:
        return None


class JWTAuth(HttpBearer):
    def authenticate(self, request, token: str):
        payload = decode_token(token)
        if not payload or payload.get('type') != 'access':
            return None
        user_id = payload.get('user_id')
        if not user_id:
            return None
        try:
            user = CustomUser.objects.get(id=user_id)
            request.user = user
            return user
        except CustomUser.DoesNotExist:
            return None


class AdminJWTAuth(JWTAuth):
    def authenticate(self, request, token: str):
        user = super().authenticate(request, token)
        if user and user.is_superuser:
            return user
        return None


jwt_auth = JWTAuth()
admin_jwt_auth = AdminJWTAuth()