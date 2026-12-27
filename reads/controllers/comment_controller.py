from rest_framework.exceptions import APIException
from rest_framework.decorators import action
from rest_framework.viewsets import ViewSet

class CommentController(ViewSet):
    def list(self, request):
        raise APIException("Endpoint not implemented.")

    def create(self, request):
        raise APIException("Endpoint not implemented.")

    def update(self, request, pk = None):
        raise APIException("Endpoint not implemented.")

    def destroy(self, request, pk = None):
        raise APIException("Endpoint not implemented.")