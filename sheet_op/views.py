from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .permissions import SheetAuthorizationPermission
from .utils import (
    create_sheet,
    delete_sheet,
    method_enabled,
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
    SheetURLSerializer,
    TemplateSheetSerializer,
)
from .models import Sheet, TemplateSheet
import json
import os


class SheetView(APIView):
    permission_classes = [SheetAuthorizationPermission]

    @method_enabled
    def get(self, request, uuid, project_name, sheet_title):
        try:
            queryset = Sheet.objects.get(id=uuid)
            is_template = hasattr(queryset, "template")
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
        if is_template:
            header_pair = queryset.template.header_pair
            headers = [key for key, value in header_pair.items() if value in headers]
        rows = sheet_data[1:]
        data = []
        for idx, row in enumerate(rows):
            row_dict = dict.fromkeys(headers, "")
            for header, value in zip(headers, row):
                row_dict[header] = value

            row_dict = {k: v for k, v in row_dict.items() if k != ""}

            data.append({"row_id": idx + 2, **row_dict})

        return Response(data)

    @method_enabled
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
            "enabled_methods": "",
        }
        serializer = CreateSheetSerializer(
            data=data, context={"user": request.user, "sheet_id": sheet_id}
        )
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
            "enabled_methods": {"GET": True, "POST": True, "PUT": True, "DELETE": True},
        }
        create_serializer = CreateSheetSerializer(
            data=data, context={"user": request.user}
        )
        create_serializer.is_valid(raise_exception=True)
        create_serializer.save()
        return Response(create_serializer.data)


class SheetDetailView(APIView):
    permission_classes = [SheetAuthorizationPermission]

    @method_enabled
    def get(self, request, uuid, project_name, sheet_title, row_id):
        try:
            queryset = Sheet.objects.get(id=uuid)
            is_template = hasattr(queryset, "template")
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
        if is_template:
            header_pair = queryset.template.header_pair
            headers = [key for key, value in header_pair.items() if value in headers[0]]
            headers = [headers]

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

    @method_enabled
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

    @method_enabled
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


class SheetProjects(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        queryset = Sheet.objects.filter(user=request.user.id)
        serializer = CreateSheetSerializer(
            queryset, many=True, context={"user": request.user}
        )
        return Response(serializer.data)


class SheetProjectDetail(APIView):
    def get(self, request, uuid):
        user = request.user
        try:
            queryset = Sheet.objects.get(id=uuid, user=user.id)
            is_template = hasattr(queryset, "template")
        except Sheet.DoesNotExist:
            return Response({"Not Found"}, status=status.HTTP_404_NOT_FOUND)
        if is_template:
            template_queryset = TemplateSheet.objects.get(
                sheet__user=user.id, sheet__id=uuid
            )
            serializer = TemplateSheetSerializer(template_queryset)
            sheet_id = queryset.sheet_id
            sheet_headers = read_sheet(user, sheet_id, "Sheet1")[0]
            data = serializer.data
            data["id"] = data.pop("sheet")
            sheet_url = queryset.sheet_id
            data["sheet_id"] = sheet_url
            data["sheet_header"] = sheet_headers
            data["project_name"] = queryset.project_name
            data["sheet_titles"] = get_sheet_metadata(user, sheet_id)[0]
            data["enabled_methods"] = queryset.enabled_methods
            return Response(data)
        else:
            serializer = CreateSheetSerializer(queryset, context={"user": request.user})
            return Response(serializer.data)

    def put(self, request, uuid):
        user = request.user
        try:
            queryset = Sheet.objects.get(id=uuid, user=user.id)
        except Sheet.DoesNotExist:
            return Response(
                {"error": "Sheet not found."}, status=status.HTTP_404_NOT_FOUND
            )
        is_template = hasattr(queryset, "template")
        if not is_template:
            serializer = CreateSheetSerializer(
                queryset, data=request.data, partial=True
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        template_queryset = TemplateSheet.objects.filter(
            sheet__user=user.id, sheet__id=uuid
        ).first()

        header_pair = template_queryset.header_pair
        new_header_pair = request.data.get("header_pair")

        title = request.data.get("title")
        header_txt = request.data.get("header_txt")
        footer_txt = request.data.get("footer_txt")

        if new_header_pair:
            for key, value in new_header_pair.items():
                header_pair[key] = value

        update_data = {
            "sheet": template_queryset.sheet.id,
            "title": title if title else template_queryset.title,
            "header_txt": header_txt if header_txt else template_queryset.header_txt,
            "footer_txt": footer_txt if footer_txt else template_queryset.footer_txt,
            "header_pair": header_pair,
        }
        project_name = request.data.get("project_name")
        if project_name:
            template_queryset.sheet.project_name = project_name
            template_queryset.sheet.save()

        serializer = TemplateSheetSerializer(template_queryset, data=update_data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        serializer.data["id"] = serializer.data.pop("sheet")
        return Response(serializer.data)

    def delete(self, request, uuid):
        user = request.user
        try:
            sheet_instance = Sheet.objects.get(id=uuid, user=user.id)

            if hasattr(sheet_instance, "template"):
                sheet_instance.template.delete()

            sheet_instance.delete()

            return Response(
                {"detail": "Sheet deleted successfully."},
                status=status.HTTP_204_NO_CONTENT,
            )

        except Sheet.DoesNotExist:
            return Response({"error": "Not Found"}, status=status.HTTP_404_NOT_FOUND)


class SheetTemplateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        file_path = os.path.join(settings.BASE_DIR, "templates.json")
        with open(file_path, "r") as file:
            templates = [json.load(file)]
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
            "enabled_methods": {"GET": True, "POST": True, "PUT": True, "DELETE": True},
        }
        create_serializer = CreateSheetSerializer(data=data)
        create_serializer.is_valid(raise_exception=True)
        create_serializer.save()
        create_template = TemplateSheetSerializer(
            data={
                "sheet": create_serializer.data.get("id"),
                "title": template_name,
                "header_txt": request.data.get("header_txt"),
                "footer_txt": request.data.get("footer_txt"),
                "header_pair": {header: header for header in headers},
            }
        )
        create_template.is_valid(raise_exception=True)
        create_template.save()
        write_sheet(request.user, sheet_id, sheet_data, "Sheet1")
        return Response(create_serializer.data, status=status.HTTP_201_CREATED)


class BasicSheetAuthView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, uuid):
        serializer = BasicAuthSerializer(
            data=request.data, context={"uuid": uuid, "user_id": request.user.id}
        )
        serializer.is_valid(raise_exception=True)
        return Response(serializer.save())


class BearerTokenAuthView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, uuid):
        serializer = BearerTokenSerializer(
            data=request.data, context={"uuid": uuid, "user_id": request.user.id}
        )
        serializer.is_valid(raise_exception=True)
        return Response(serializer.save())


class NoneAuthView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, uuid):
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


class UpdateMethodView(APIView):
    def put(self, request, uuid):
        try:
            sheet = Sheet.objects.get(id=uuid, user=request.user)
        except Sheet.DoesNotExist:
            return Response(
                {"error": "Sheet not found."}, status=status.HTTP_404_NOT_FOUND
            )

        methods = request.data.get("enabled_methods")
        if not isinstance(methods, dict):
            return Response(
                {"error": "Invalid format. 'enabled_methods' should be a dictionary."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        sheet.enabled_methods = methods
        sheet.save()
        return Response(
            {"detail": "Method updated successfully."},
            status=status.HTTP_200_OK,
        )
