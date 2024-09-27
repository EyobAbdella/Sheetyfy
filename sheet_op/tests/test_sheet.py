from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
import pytest


@pytest.mark.django_db
class TestCreateSheet:
    def test_if_user_is_anonymous_returns_401(self):
        client = APIClient()
        response = client.post("/api/sheet/", {})
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_if_user_not_provide_sheet_url_returns_400(self):
        client = APIClient()
        client.force_authenticate(user=User())
        response = client.post("/api/sheet/", {})
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestSheetAuthentication:
    def test_basic_auth_if_user_is_anonymous_returns_401(self):
        client = APIClient()
        response = client.post(
            "/api/sheet/19e7024f-0c4a-4c82-9b1a-25fbdaaa4438/restaurant_menu/auth/basic/",
            {"username": "a", "password": "b"},
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_bearer_token_auth_if_user_is_anonymous_returns_401(self):
        client = APIClient()
        response = client.post(
            "/api/sheet/19e7024f-0c4a-4c82-9b1a-25fbdaaa4438/restaurant_menu/auth/bearer-token/",
            {"token": "jslkdfiesldk"},
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_none_auth_if_user_is_anonymous_returns_401(self):
        client = APIClient()
        response = client.post(
            "/api/sheet/19e7024f-0c4a-4c82-9b1a-25fbdaaa4438/restaurant_menu/auth/none/",
            {},
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestSheetDeletion:
    def test_if_user_is_anonymous_returns_401(self):
        client = APIClient()
        response = client.delete(
            "/api/sheet/19e7024f-0c4a-4c82-9b1a-25fbdaaa4438/restaurant_menu/"
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
