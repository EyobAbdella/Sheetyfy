from django.conf import settings
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from authentication.models import GoogleSheetToken


def store_tokens(user, access_token, refresh_token):
    token, created = GoogleSheetToken.objects.update_or_create(
        user=user,
    )
    token.set_access_token(access_token)
    token.set_refresh_token(refresh_token)
    token.save()


def read_sheet(user, sheet_id):

    try:
        token = GoogleSheetToken.objects.get(user=user)
    except GoogleSheetToken.DoesNotExist:
        return None

    credentials = Credentials(
        token=token.get_access_token(),
        refresh_token=token.get_refresh_token(),
        token_uri="https://oauth2.googleapis.com/token",
        client_id=settings.GOOGLE_OAUTH2_CLIENT_ID,
        client_secret=settings.GOOGLE_OAUTH2_CLIENT_SECRET,
        scopes=["https://www.googleapis.com/auth/spreadsheets"],
    )

    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
        store_tokens(user, credentials.token, token.get_refresh_token())
        # TODO use the new generated token

    service = build("sheets", "v4", credentials=credentials)
    range_name = "Sheet1!A1:D10"
    sheet = service.spreadsheets()

    result = sheet.values().get(spreadsheetId=sheet_id, range=range_name).execute()

    return result.get("values", [])


def write_sheet(user, sheet_id, values):
    try:
        token = GoogleSheetToken.objects.get(user=user)
    except GoogleSheetToken.DoesNotExist:
        return None

    credentials = Credentials(
        token=token.get_access_token(),
        refresh_token=token.get_refresh_token(),
        token_uri="https://oauth2.googleapis.com/token",
        client_id=settings.GOOGLE_OAUTH2_CLIENT_ID,
        client_secret=settings.GOOGLE_OAUTH2_CLIENT_SECRET,
        scopes=["https://www.googleapis.com/auth/spreadsheets"],
    )

    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
        store_tokens(user, credentials.token, token.get_refresh_token())
        # Update credentials

    service = build("sheets", "v4", credentials=credentials)
    sheet = service.spreadsheets()

    body = {"values": values}

    result = (
        sheet.values()
        .append(
            spreadsheetId=sheet_id,
            range="sheet1",
            valueInputOption="RAW",
            body=body,
            insertDataOption="INSERT_ROWS",
        )
        .execute()
    )

    return result
