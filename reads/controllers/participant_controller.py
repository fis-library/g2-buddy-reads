from rest_framework.exceptions import APIException
from rest_framework.decorators import action
from rest_framework.viewsets import ViewSet
from rest_framework.permissions import AllowAny

from reads.exceptions import EndpointNotImplementedException

class ParticipantController(ViewSet):
    permission_classes = [AllowAny]

    @action(detail = False, methods = ["put"])
    def me(self, request):
        raise EndpointNotImplementedException()

    def list(self, request):
        raise EndpointNotImplementedException()

    def destroy(self, request, pk = None):
        raise EndpointNotImplementedException()
