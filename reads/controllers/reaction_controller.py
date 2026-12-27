from rest_framework.exceptions import APIException
from rest_framework.decorators import action
from rest_framework.viewsets import ViewSet

class ReactionController(ViewSet):
    @action(detail = False, methods = ["put", "delete"])
    def me(self, request):
        raise APIException("Endpoint not implemented.")