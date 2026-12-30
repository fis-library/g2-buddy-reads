from drf_spectacular.utils import extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ViewSet

from reads.exceptions import EndpointNotImplementedException


# Sin implementar: quitar el exclude al hacer el endpoint y documentarlo.
@extend_schema(exclude=True)
class CommentController(ViewSet):
    permission_classes = [AllowAny]

    def list(self, request):
        raise EndpointNotImplementedException()

    def create(self, request):
        raise EndpointNotImplementedException()

    def update(self, request, pk = None):
        raise EndpointNotImplementedException()

    def destroy(self, request, pk = None):
        raise EndpointNotImplementedException()
