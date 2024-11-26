from functools import wraps
from django.conf import settings
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from authentication.models import GoogleSheetToken
from rest_framework.response import Response
from rest_framework import status
from .models import Sheet


def store_tokens(user, access_token, refresh_token):
    token, created = GoogleSheetToken.objects.update_or_create(user=user)
    token.set_access_token(access_token)
    token.set_refresh_token(refresh_token)
    token.save()


def get_credentials(user):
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

    if not credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
        store_tokens(user, credentials.token, token.get_refresh_token())

    return credentials


def get_sheet_metadata(user, sheet_id):
    credentials = get_credentials(user)
    if not credentials:
        return None

    service = build("sheets", "v4", credentials=credentials)
    spreadsheet = service.spreadsheets().get(spreadsheetId=sheet_id).execute()

    sheet_titles = [
        sheet["properties"]["title"] for sheet in spreadsheet.get("sheets", [])
    ]

    project_name = spreadsheet.get("properties", {}).get("title", "Untitled")
    return sheet_titles, project_name


def read_sheet(user, sheet_id, range_name):
    credentials = get_credentials(user)
    if not credentials:
        return None

    service = build("sheets", "v4", credentials=credentials)
    sheet = service.spreadsheets()
    result = sheet.values().get(spreadsheetId=sheet_id, range=range_name).execute()

    return result.get("values", [])


def write_sheet(user, sheet_id, values, range_name):
    credentials = get_credentials(user)
    if not credentials:
        return None

    service = build("sheets", "v4", credentials=credentials)
    sheet = service.spreadsheets()

    body = {"values": values}

    result = (
        sheet.values()
        .append(
            spreadsheetId=sheet_id,
            range=range_name,
            valueInputOption="RAW",
            body=body,
            insertDataOption="INSERT_ROWS",
        )
        .execute()
    )

    return result


def update_sheet(user, sheet_id, values, range_name):
    credentials = get_credentials(user)
    if not credentials:
        return None

    service = build("sheets", "v4", credentials=credentials)
    sheet = service.spreadsheets()

    body = {"values": [values]}

    result = (
        sheet.values()
        .update(
            spreadsheetId=sheet_id,
            range=range_name,
            valueInputOption="RAW",
            body=body,
        )
        .execute()
    )

    return result


def delete_sheet(user, sheet_id, row_id, sheet_title):
    credentials = get_credentials(user)
    if not credentials:
        return None

    service = build("sheets", "v4", credentials=credentials)

    row_index = int(row_id) - 1

    spreadsheet = service.spreadsheets().get(spreadsheetId=sheet_id).execute()
    sheet_list = spreadsheet.get("sheets", [])

    sheet_id_number = None
    for sheet in sheet_list:
        if sheet["properties"]["title"].lower() == sheet_title.lower():
            sheet_id_number = sheet["properties"]["sheetId"]
            break

    if sheet_id_number is None:
        return None

    requests = [
        {
            "deleteDimension": {
                "range": {
                    "sheetId": sheet_id_number,
                    "dimension": "ROWS",
                    "startIndex": row_index,
                    "endIndex": row_index + 1,
                }
            }
        }
    ]

    body = {"requests": requests}
    result = (
        service.spreadsheets().batchUpdate(spreadsheetId=sheet_id, body=body).execute()
    )

    return result


def create_sheet(user, title):
    credentials = get_credentials(user)
    if not credentials:
        return None

    service = build("sheets", "v4", credentials=credentials)

    spreadsheet = {"properties": {"title": title}}

    result = (
        service.spreadsheets()
        .create(body=spreadsheet, fields="spreadsheetId,properties")
        .execute()
    )

    spreadsheet_id = result.get("spreadsheetId")
    spreadsheet_title = result.get("properties", {}).get("title")

    return spreadsheet_id


def method_enabled(view_func):
    @wraps(view_func)
    def wrapper(self, request, *args, **kwargs):
        uuid = kwargs.get("uuid")
        try:
            sheet = Sheet.objects.get(id=uuid)
        except Sheet.DoesNotExist:
            return Response(
                {"error": "Sheet not found."}, status=status.HTTP_404_NOT_FOUND
            )

        method = request.method.upper()
        enabled_methods = sheet.enabled_methods
        if not enabled_methods.get(method, False):
            return Response(
                {"error": f"The {method} method is not enabled for this sheet."},
                status=status.HTTP_403_FORBIDDEN,
            )
        return view_func(self, request, *args, **kwargs)

    return wrapper
