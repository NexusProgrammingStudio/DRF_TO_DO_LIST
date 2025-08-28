import logging

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger("core")


def custom_exception_handler(exc, context):
    """
    Custom exception handler for DRF that logs exceptions centrally and returns
    a consistent JSON response shape.
    """
    # Call REST framework's default exception handler first,
    # to get the standard error response.
    response = exception_handler(exc, context)

    # Log the exception with useful context
    view = context.get("view", None)
    request = context.get("request", None)
    view_name = type(view).__name__ if view else "unknown"

    # Don't log 400-type validation errors at ERROR level (they are client issues),
    # log them as INFO, but log server errors (5xx) as ERROR.
    if response is None:
        # Unhandled server error (likely 500)
        logger.exception("Unhandled exception in view=%s path=%s", view_name, getattr(request, "path", "-"))
        return Response(
            {"detail": "Internal server error."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    status_code = response.status_code

    if 400 <= status_code < 500:
        logger.info("Client error: view=%s path=%s status=%s errors=%s",
                    view_name, getattr(request, "path", "-"), status_code, response.data)
    else:
        logger.error("Server error: view=%s path=%s status=%s errors=%s",
                     view_name, getattr(request, "path", "-"), status_code, response.data)

    # Optionally, normalize the response format
    normalized = {
        "status": "error",
        "code": status_code,
        "errors": response.data,
    }
    return Response(normalized, status=status_code)
