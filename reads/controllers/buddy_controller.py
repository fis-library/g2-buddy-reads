from rest_framework.exceptions import APIException
from rest_framework.decorators import action
from rest_framework.viewsets import ViewSet

class BuddyController(ViewSet):
    @action(detail = False, methods = ["put"])
    def me(self, request):
        raise APIException("Endpoint not implemented.")

    def list(self, request):
        raise APIException("Endpoint not implemented.")

    def destroy(self, request, pk = None):
        raise APIException("Endpoint not implemented.")