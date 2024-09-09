from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from sheet_op.utils import read_sheet, write_sheet
from .serializers import GetSheetSerializer


class GetSheet(APIView):
    def get(self, request):
        sheet_url = request.query_params.get("sheet_url")
        if not sheet_url:
            return Response(
                {"detail": "sheet_url parameter is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = GetSheetSerializer(data={"sheet_url": sheet_url})
        serializer.is_valid(raise_exception=True)
        sheet_id = serializer.get_sheet_id()

        sheet_data = read_sheet(request.user, sheet_id)

        if not sheet_data:
            return Response(
                {"detail": "No data found in the Google Sheet."},
                status=status.HTTP_404_NOT_FOUND,
            )

        headers = sheet_data[0]
        data = [dict(zip(headers, row)) for row in sheet_data[1:]]

        return Response(data)

    def post(self, request):
        sheet_url = request.query_params.get("sheet_url")
        if not sheet_url:
            return Response(
                {"detail": "sheet_url parameter is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = GetSheetSerializer(data={"sheet_url": sheet_url})
        serializer.is_valid(raise_exception=True)
        sheet_id = serializer.get_sheet_id()

        if not request.data:
            return Response(
                {"detail": "No data provided for creation."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        values = [list(item.values()) for item in request.data]
        result = write_sheet(request.user, sheet_id, values)
        print(result)

        return Response(
            {"detail": "data created successfully."}, status=status.HTTP_201_CREATED
        )
