from rest_framework.exceptions import APIException
from rest_framework.decorators import action
from rest_framework.viewsets import ViewSet

class BuddyReadController(ViewSet):
    @action(detail = False, methods = ["get"])
    def me(self, request):
        raise APIException("Endpoint not implemented.")

    @action(detail = False, methods = ["post"])
    def join(self, request):
        raise APIException("Endpoint not implemented.")

    def create(self, request):
        raise APIException("Endpoint not implemented.")

    def retrieve(self, request, pk = None):
        raise APIException("Endpoint not implemented.")

    def update(self, request, pk = None):
        raise APIException("Endpoint not implemented.")

    def destroy(self, request, pk = None):
        raise APIException("Endpoint not implemented.")