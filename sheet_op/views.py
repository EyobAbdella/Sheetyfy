from rest_framework.views import APIView
from rest_framework.response import Response

from sheet_op.utils import read_sheet
from .serializers import GetSheetSerializer


class GetSheet(APIView):
    def post(self, request):
        serializer = GetSheetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        sheet_id = serializer.get_sheet_id()

        sheet_data = read_sheet(request.user, sheet_id)

        if not sheet_data:
            return Response(
                {"detail": "No data found in the Google Sheet."}, status=404
            )

        keys = sheet_data[0]
        data = [dict(zip(keys, row)) for row in sheet_data[1:]]

        return Response(data)
