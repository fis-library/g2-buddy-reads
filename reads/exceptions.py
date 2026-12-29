from rest_framework.views import exception_handler
from rest_framework.exceptions import APIException


class EndpointNotImplementedException(APIException):
    status_code = 500
    default_code = "Endpoint not implemented"
    default_detail = "Requested endpoint has not been implemented yet."


def buddy_reads_exception_handler(exception, context):
    response = exception_handler(exception, context)

    if response is not None:
        response.data["statusCode"] = response.status_code
    return response