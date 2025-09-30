import json
import logging
import time

from django.http import HttpRequest, HttpResponse

logger = logging.getLogger("api.calls")

SENSITIVE_KEYS = {"password", "token", "secret", "authorization"}

def _client_ip(request):
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    return xff.split(",")[0].strip() if xff else request.META.get("REMOTE_ADDR", "")

def _redact(data):
    if isinstance(data, dict):
        return {k: "***" if k.lower() in SENSITIVE_KEYS else v for k, v in data.items()}
    return data

class APICallLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        if not request.path.startswith("/api/"):
            return self.get_response(request)

        start = time.perf_counter()
        try:
            response = self.get_response(request)
            status = response.status_code
            error = None
        except Exception as e:
            response = None
            status = 500
            error = str(e)
            raise
        finally:
            duration = round((time.perf_counter() - start) * 1000, 2)
            log = {
                "method": request.method,
                "path": request.get_full_path(),
                "status": status,
                "duration_ms": duration,
                "ip": _client_ip(request),
                "user": request.user.email if request.user.is_authenticated else None,
                "error": error,
            }
            logger.info(json.dumps(log))

        return response
