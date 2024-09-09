from rest_framework.views import APIView
from rest_framework.response import Response

from sheet_op.utils import read_google_sheet
from .serializers import GetSheetSerializer


class GetSheet(APIView):
    def post(self, request):
        serializer = GetSheetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        sheet_id = serializer.get_sheet_id()
        read_google_sheet(request.user, sheet_id)
        return Response({"Correct Sheet URL."})
