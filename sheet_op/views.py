from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from sheet_op.utils import (
    delete_sheet,
    read_sheet,
    get_sheet_metadata,
    update_sheet,
    write_sheet,
)
from .serializers import CreateSheetSerializer, SheetURLSerializer


class SheetView(APIView):
    def get(self, request, sheet_title):
        sheet_url = request.query_params.get("sheet_url")
        if not sheet_url:
            return Response(
                {"detail": "sheet_url parameter is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = SheetURLSerializer(data={"sheet_url": sheet_url})
        serializer.is_valid(raise_exception=True)
        sheet_id = serializer.get_sheet_id()

        sheet_data = read_sheet(request.user, sheet_id, sheet_title)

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
            data.append({"row_id": idx + 2, **row_dict})

        return Response(data)

    def post(self, request, sheet_title):
        sheet_url = request.query_params.get("sheet_url")
        if not sheet_url:
            return Response(
                {"detail": "sheet_url parameter is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = SheetURLSerializer(data={"sheet_url": sheet_url})
        serializer.is_valid(raise_exception=True)
        sheet_id = serializer.get_sheet_id()

        if not request.data:
            return Response(
                {"detail": "No data provided for creation."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        header = read_sheet(request.user, sheet_id, f"{sheet_title}!1:1")
        values = [
            [data[key] if data.get(key) else "" for key in header[0]]
            for data in request.data
        ]

        write_sheet(request.user, sheet_id, values, sheet_title)
        return Response(
            {"detail": "Data created successfully."}, status=status.HTTP_201_CREATED
        )


class CreateSheetView(APIView):
    def get(self, request):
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

        sheet_titles = {
            "project_name": meta_data[1],
            "sheet_titles": [{"title": title} for title in meta_data[0]],
        }

        return Response(sheet_titles)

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
            "sheet_titles": [{"title": title} for title in meta_data[0]],
        }
        create_serializer = CreateSheetSerializer(data=data)
        create_serializer.is_valid(raise_exception=True)
        create_serializer.save()
        return Response(create_serializer.data)


class SheetDetailView(APIView):
    def get(self, request, sheet_title, row_id):
        sheet_url = request.query_params.get("sheet_url")
        if not sheet_url:
            return Response(
                {"detail": "sheet_url parameter is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = SheetURLSerializer(data={"sheet_url": sheet_url})
        serializer.is_valid(raise_exception=True)
        sheet_id = serializer.get_sheet_id()
        if row_id <= 1:
            return Response({"detail": "Row start from 2"})

        sheet_data = read_sheet(
            request.user, sheet_id, f"{sheet_title}!{row_id}:{row_id}"
        )
        headers = read_sheet(request.user, sheet_id, f"{sheet_title}!1:1")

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

    def put(self, request, sheet_title, row_id):
        sheet_url = request.query_params.get("sheet_url")
        if not sheet_url:
            return Response(
                {"detail": "sheet_url parameter is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = SheetURLSerializer(data={"sheet_url": sheet_url})
        serializer.is_valid(raise_exception=True)
        sheet_id = serializer.get_sheet_id()

        if not request.data:
            return Response(
                {"detail": "No data provided for creation."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        header = read_sheet(request.user, sheet_id, f"{sheet_title}!1:1")
        data = request.data
        values = [data.get(key) for key in header[0]]

        update_sheet(
            request.user, sheet_id, values, f"{sheet_title}!A{row_id}:Z{row_id}"
        )
        return Response({"detail": "Data updated successfully."})

    def delete(self, request, sheet_title, row_id):
        sheet_url = request.query_params.get("sheet_url")
        if not sheet_url:
            return Response(
                {"detail": "sheet_url parameter is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = SheetURLSerializer(data={"sheet_url": sheet_url})
        serializer.is_valid(raise_exception=True)
        sheet_id = serializer.get_sheet_id()

        delete_sheet(request.user, sheet_id, row_id, sheet_title)
        return Response(
            {"detail": "Deleted successfully."}, status=status.HTTP_204_NO_CONTENT
        )
