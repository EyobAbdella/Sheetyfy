from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .permissions import SheetAuthorizationPermission
from .utils import (
    create_sheet,
    delete_sheet,
    read_sheet,
    get_sheet_metadata,
    update_sheet,
    write_sheet,
)
from .serializers import (
    BasicAuthSerializer,
    BearerTokenSerializer,
    CreateSheetSerializer,
    NoneAuthSerializer,
    SheetTitleSerializer,
    SheetURLSerializer,
)
from .models import Sheet, SheetTitle
import json
import os


class SheetView(APIView):
    permission_classes = [SheetAuthorizationPermission]

    def get(self, request, uuid, project_name, sheet_title):
        try:
            queryset = Sheet.objects.get(id=uuid)
        except Sheet.DoesNotExist:
            return Response({""}, status=status.HTTP_404_NOT_FOUND)
        serializer = CreateSheetSerializer(queryset)
        sheet_id = serializer.data.get("sheet_id")
        user = serializer.data.get("user")

        sheet_data = read_sheet(user, sheet_id, sheet_title)

        if not sheet_data:
            return Response(
                {"detail": "No data found in the Google Sheet."},
                status=status.HTTP_404_NOT_FOUND,
            )

        headers = sheet_data[0]
        rows = sheet_data[1:]
        data = []
        for idx, row in enumerate(rows):
            row_dict = dict.fromkeys(headers, "")
            for header, value in zip(headers, row):
                row_dict[header] = value

            row_dict = {k: v for k, v in row_dict.items() if k != ""}

            data.append({"row_id": idx + 2, **row_dict})

        return Response(data)

    def post(self, request, uuid, project_name, sheet_title):
        try:
            queryset = Sheet.objects.get(id=uuid)
        except Sheet.DoesNotExist:
            return Response({""}, status=status.HTTP_404_NOT_FOUND)
        serializer = CreateSheetSerializer(queryset)
        sheet_id = serializer.data.get("sheet_id")
        user = serializer.data.get("user")

        if not request.data:
            return Response(
                {"detail": "No data provided for creation."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        header = read_sheet(user, sheet_id, f"{sheet_title}!1:1")
        values = [
            [data[key] if data.get(key) else "" for key in header[0]]
            for data in request.data
        ]

        write_sheet(user, sheet_id, values, sheet_title)
        return Response(
            {"detail": "Data created successfully."}, status=status.HTTP_201_CREATED
        )


class CreateSheetView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        sheet_url = request.query_params.get("sheet_url")
        if not sheet_url:
            return Response(
                {"detail": "sheet_url parameter is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        url_serializer = SheetURLSerializer(data={"sheet_url": sheet_url})
        url_serializer.is_valid(raise_exception=True)
        sheet_id = url_serializer.get_sheet_id()

        meta_data = get_sheet_metadata(request.user, sheet_id)

        data = {
            "user": request.user.id,
            "project_name": meta_data[1],
            "sheet_id": sheet_id,
            "sheet_title": [{"title": title} for title in meta_data[0]],
        }
        serializer = CreateSheetSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.data)

    def post(self, request):
        sheet_url = request.query_params.get("sheet_url")
        if not sheet_url:
            return Response(
                {"detail": "sheet_url parameter is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = SheetURLSerializer(data={"sheet_url": sheet_url})
        serializer.is_valid(raise_exception=True)
        sheet_id = serializer.get_sheet_id()

        meta_data = get_sheet_metadata(request.user, sheet_id)
        data = {
            "user": request.user.id,
            "project_name": meta_data[1],
            "sheet_id": sheet_id,
            "sheet_title": [{"title": title} for title in meta_data[0]],
        }
        create_serializer = CreateSheetSerializer(data=data)
        create_serializer.is_valid(raise_exception=True)
        create_serializer.save()
        return Response(create_serializer.data)


class SheetDetailView(APIView):
    permission_classes = [SheetAuthorizationPermission]

    def get(self, request, uuid, project_name, sheet_title, row_id):
        try:
            queryset = Sheet.objects.get(id=uuid)
        except Sheet.DoesNotExist:
            return Response({""}, status=status.HTTP_404_NOT_FOUND)
        serializer = CreateSheetSerializer(queryset)
        sheet_id = serializer.data.get("sheet_id")
        user = serializer.data.get("user")

        if int(row_id) <= 1:
            return Response(
                {"detail": "Row start from 2"}, status=status.HTTP_400_BAD_REQUEST
            )

        sheet_data = read_sheet(user, sheet_id, f"{sheet_title}!{row_id}:{row_id}")
        headers = read_sheet(user, sheet_id, f"{sheet_title}!1:1")

        if not sheet_data:
            return Response(
                {"detail": "No data found in the Google Sheet."},
                status=status.HTTP_404_NOT_FOUND,
            )

        data = []
        row_dict = dict.fromkeys(headers[0], "")
        for header, value in zip(headers[0], sheet_data[0]):
            row_dict[header] = value
        data.append({"row_id": row_id, **row_dict})

        return Response(data)

    def put(self, request, uuid, project_name, sheet_title, row_id):
        try:
            queryset = Sheet.objects.get(id=uuid)
        except Sheet.DoesNotExist:
            return Response({""}, status=status.HTTP_404_NOT_FOUND)
        serializer = CreateSheetSerializer(queryset)
        sheet_id = serializer.data.get("sheet_id")
        user = serializer.data.get("user")

        if int(row_id) <= 1:
            return Response(
                {"detail": "Row start from 2"}, status=status.HTTP_400_BAD_REQUEST
            )

        if not request.data:
            return Response(
                {"detail": "No data provided for creation."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        header = read_sheet(user, sheet_id, f"{sheet_title}!1:1")
        data = request.data
        values = [data.get(key) for key in header[0]]

        update_sheet(user, sheet_id, values, f"{sheet_title}!A{row_id}:Z{row_id}")
        return Response({"detail": "Data updated successfully."})

    def delete(self, request, uuid, project_name, sheet_title, row_id):
        try:
            queryset = Sheet.objects.get(id=uuid)
        except Sheet.DoesNotExist:
            return Response({""}, status=status.HTTP_404_NOT_FOUND)
        serializer = CreateSheetSerializer(queryset)
        sheet_id = serializer.data.get("sheet_id")
        user = serializer.data.get("user")
        if int(row_id) <= 1:
            return Response(
                {"detail": "Row start from 2"}, status=status.HTTP_400_BAD_REQUEST
            )
        delete_sheet(user, sheet_id, row_id, sheet_title)
        return Response(
            {"detail": "Deleted successfully."}, status=status.HTTP_204_NO_CONTENT
        )


class SheetTitleView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, uuid, project_name):
        queryset = SheetTitle.objects.filter(
            sheet__id=uuid, sheet__user=request.user.id
        )
        serializer = SheetTitleSerializer(queryset, many=True)
        return Response(serializer.data)

    def delete(self, request, uuid, project_name):
        queryset = SheetTitle.objects.filter(
            sheet__id=uuid, sheet__user=request.user.id
        )
        queryset.delete()

        return Response(
            {"detail": "Google Sheet API deleted"}, status=status.HTTP_204_NO_CONTENT
        )


class SheetProjects(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        queryset = Sheet.objects.filter(user=request.user.id)
        serializer = CreateSheetSerializer(queryset, many=True)
        return Response(serializer.data)


class SheetTemplateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        file_path = os.path.join(settings.BASE_DIR, "templates.json")
        with open(file_path, "r") as file:
            templates = json.load(file)
        return Response(templates)

    def post(self, request):
        file_path = os.path.join(settings.BASE_DIR, "templates.json")
        with open(file_path, "r") as file:
            templates = json.load(file)
        template_name = request.data.get("template_name")
        values = templates.get(template_name)
        if not values:
            return Response(
                {"detail": "Sheet Template Not Found."}, status.HTTP_404_NOT_FOUND
            )
        headers = list(values[0].keys())
        sheet_data = [headers]
        for item in values:
            row = [item.get(header, "") for header in headers]
            sheet_data.append(row)

        sheet_id = create_sheet(request.user, template_name)
        data = {
            "user": request.user.id,
            "project_name": template_name,
            "sheet_id": sheet_id,
            "sheet_title": [{"title": "Sheet1"}],
        }
        create_serializer = CreateSheetSerializer(data=data)
        create_serializer.is_valid(raise_exception=True)
        create_serializer.save()
        write_sheet(request.user, sheet_id, sheet_data, "Sheet1")
        return Response(
            {"detail": "Created successfully."}, status=status.HTTP_204_NO_CONTENT
        )


class BasicSheetAuthView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, uuid, project_name):
        serializer = BasicAuthSerializer(
            data=request.data, context={"uuid": uuid, "user_id": request.user.id}
        )
        serializer.is_valid(raise_exception=True)
        return Response(serializer.save())


class BearerTokenAuthView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, uuid, project_name):
        serializer = BearerTokenSerializer(
            data=request.data, context={"uuid": uuid, "user_id": request.user.id}
        )
        serializer.is_valid(raise_exception=True)
        return Response(serializer.save())


class NoneAuthView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, uuid, project_name):
        serializer = NoneAuthSerializer(
            data=request.data, context={"uuid": uuid, "user_id": request.user.id}
        )
        serializer.is_valid(raise_exception=True)
        return Response(serializer.save())


class HeaderView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, uuid, project_name, sheet_title):
        try:
            queryset = Sheet.objects.get(id=uuid, user=request.user)
        except Sheet.DoesNotExist:
            return Response({"Not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = CreateSheetSerializer(queryset)
        sheet_id = serializer.data.get("sheet_id")
        user = serializer.data.get("user")
        range_name = f"{sheet_title}!1:1"
        sheet_data = read_sheet(user, sheet_id, range_name)
        if not sheet_data:
            return Response(
                {"detail": "No data found in the Google Sheet."},
                status=status.HTTP_404_NOT_FOUND,
            )
        headers = {
            "headers": {
                str(index + 1): header for index, header in enumerate(sheet_data[0])
            }
        }
        return Response(headers, status=status.HTTP_200_OK)

    def put(self, request, uuid, project_name, sheet_title):
        try:
            queryset = Sheet.objects.get(id=uuid, user=request.user)
        except Sheet.DoesNotExist:
            return Response({""}, status=status.HTTP_404_NOT_FOUND)
        serializer = CreateSheetSerializer(queryset)
        sheet_id = serializer.data.get("sheet_id")
        user = serializer.data.get("user")

        if not request.data:
            return Response(
                {"detail": "No data provided for update."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        header = read_sheet(user, sheet_id, f"{sheet_title}!1:1")[0]
        data = request.data
        for key, value in data.items():
            header[int(key) - 1] = value
        update_sheet(user, sheet_id, header, f"{sheet_title}!1:1")
        return Response({"detail": "Header updated successfully."})
