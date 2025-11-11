
# Create your views here.

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status


class DataImportView(APIView):
    def get(self, request):
        return Response({"message": "Import endpoint ready"}, status=status.HTTP_200_OK)
