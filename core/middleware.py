import logging

from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger("core")

SENSITIVE_FIELDS = {"password", "token", "access", "refresh"}


def _mask_sensitive(data):
    if not isinstance(data, dict):
        return data
    out = {}
    for k, v in data.items():
        if k.lower() in SENSITIVE_FIELDS:
            out[k] = "********"
        else:
            out[k] = v
    return out


class RequestLoggingMiddleware(MiddlewareMixin):
    """
    Logs incoming requests and outgoing responses.
    Avoid logging full bodies for POST/PUT that might contain sensitive data.
    """

    def process_request(self, request):
        try:
            body = {}
            if request.method in ("POST", "PUT", "PATCH"):
                try:
                    # DRF Request has `.data`, Django HttpRequest has `.POST` / body
                    data = getattr(request, "data", None)
                    if data is None:
                        data = request.POST.dict() if hasattr(request, "POST") else {}
                    if isinstance(data, dict):
                        body = _mask_sensitive(data)
                    else:
                        body = "[non-json body]"
                except Exception:
                    body = "[unreadable]"
            logger.info("REQUEST %s %s user=%s body=%s", request.method, request.get_full_path(),
                        getattr(request, "user", None), body)
        except Exception:
            logger.exception("Failed to log request")

    def process_response(self, request, response):
        try:
            # Log basic response info; avoid large payloads
            logger.info("RESPONSE %s %s status=%s", request.method, request.get_full_path(), response.status_code)
        except Exception:
            logger.exception("Failed to log response")
        return response
