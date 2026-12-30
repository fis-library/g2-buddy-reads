from rest_framework.exceptions import APIException
from rest_framework.views import exception_handler


class EndpointNotImplementedException(APIException):
    status_code = 500
    default_code = "ENDPOINT_NOT_IMPLEMENTED"
    default_detail = "Requested endpoint has not been implemented yet."


class FeatureNotInPlanException(APIException):
    status_code = 403
    default_code = "FEATURE_NOT_IN_PLAN"
    default_detail = "Requested feature is not included in the current plan or you have reached your limit."


class SpaceUnavailableException(APIException):
    status_code = 503
    default_code = "SPACE_UNAVAILABLE"
    default_detail = "Plan limits can't be checked right now. Please try again later."


def buddy_reads_exception_handler(exception, context):
    response = exception_handler(exception, context)

    if response is not None:
        response.data["statusCode"] = response.status_code
    return response