from rest_framework.exceptions import APIException
from rest_framework.decorators import action
from rest_framework.viewsets import ViewSet
from rest_framework.permissions import AllowAny

from reads.exceptions import EndpointNotImplementedException

class ReactionController(ViewSet):
    permission_classes = [AllowAny]

    @action(detail = False, methods = ["put", "delete"])
    def me(self, request):
        raise EndpointNotImplementedException()
