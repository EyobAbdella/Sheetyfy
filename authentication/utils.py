from django.conf import settings
from django.utils import timezone
from rest_framework_simplejwt.authentication import JWTAuthentication
from datetime import timedelta
from .models import GoogleSheetToken
import requests


class CustomJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        try:
            header = self.get_header(request)

            if header is None:
                raw_token = request.COOKIES.get(settings.AUTH_COOKIE)
            else:
                raw_token = self.get_raw_token(header)

            if raw_token is None:
                return None

            validated_token = self.get_validated_token(raw_token)

            return self.get_user(validated_token), validated_token
        except:
            return None


class GoogleSheetTokenManager:
    def __init__(self, user):
        self.user = user

    def store_tokens(self, access_token, refresh_token, expires_in):
        token_expires_at = timezone.now() + timedelta(seconds=expires_in)
        token, created = GoogleSheetToken.objects.update_or_create(
            user=self.user,
            defaults={
                "token_expires_at": token_expires_at,
            },
        )
        token.set_access_token(access_token)
        token.set_refresh_token(refresh_token)
        token.save()

    def get_valid_access_token(self):
        try:
            token = GoogleSheetToken.objects.get(user=self.user)
        except GoogleSheetToken.DoesNotExist:
            return None

        if token.is_access_token_expired():
            decrypted_refresh_token = token.get_refresh_token()

            new_tokens = self.refresh_google_tokens(decrypted_refresh_token)
            self.store_tokens(
                new_tokens["access_token"],
                new_tokens["refresh_token"],
                new_tokens["expires_in"],
            )
            return new_tokens["access_token"]

        return token.get_access_token()

    @staticmethod
    def refresh_google_tokens(refresh_token):
        token_url = "https://oauth2.googleapis.com/token"
        data = {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
        }
        response = requests.post(token_url, data=data)
        response.raise_for_status()
        return response.json()
