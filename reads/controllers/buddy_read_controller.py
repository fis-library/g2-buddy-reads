from rest_framework.exceptions import APIException
from rest_framework.decorators import action
from rest_framework.viewsets import ViewSet
from rest_framework.permissions import AllowAny

from reads.exceptions import EndpointNotImplementedException

class BuddyReadController(ViewSet):
    permission_classes = [AllowAny]

    @action(detail = False, methods = ["get"])
    def me(self, request):
        raise EndpointNotImplementedException()

    @action(detail = False, methods = ["post"])
    def join(self, request):
        raise EndpointNotImplementedException()

    def create(self, request):
        raise EndpointNotImplementedException()

    def retrieve(self, request, pk = None):
        raise EndpointNotImplementedException()

    def update(self, request, pk = None):
        raise EndpointNotImplementedException()

    def destroy(self, request, pk = None):
        raise EndpointNotImplementedException()
