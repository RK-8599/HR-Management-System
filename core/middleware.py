import ipaddress
import uuid

from django.conf import settings
from django.shortcuts import redirect
from django.urls import reverse

from . import context
from .policies import needs_mfa

CONTENT_SECURITY_POLICY = "; ".join([
    "default-src 'none'", "script-src 'self'", "style-src 'self'", "img-src 'self' data:",
    "font-src 'self'", "connect-src 'self'", "form-action 'self'", "base-uri 'none'", "frame-ancestors 'none'",
])


class RequestContextMiddleware:
    """Give each request an ID, resolve the real client address, publish both."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.request_id = uuid.uuid4().hex
        self.resolve_client_ip(request)
        token = context.set_request(request)
        try:
            response = self.get_response(request)
        finally:
            context.reset_request(token)
        response["X-Request-ID"] = request.request_id
        return response

    @staticmethod
    def resolve_client_ip(request):
        # Each trusted proxy appends one address, so count from the right.
        # Anything further left was supplied by the client and can be forged.
        count = settings.TRUSTED_PROXY_COUNT
        if not count:
            return
        chain = [part.strip() for part in request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")]
        if len(chain) < count:
            return
        try:
            request.META["REMOTE_ADDR"] = str(ipaddress.ip_address(chain[-count]))
        except ValueError:
            pass


class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault("Content-Security-Policy", CONTENT_SECURITY_POLICY)
        response.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()")
        response.setdefault("Cross-Origin-Resource-Policy", "same-origin")
        # HR pages hold personal data: keep them out of browser and proxy caches.
        response.setdefault("Cache-Control", "no-store, private")
        return response


class MFAMiddleware:
    """Hold a signed-in user at the second factor until it is verified."""

    allowed = ("mfa_verify", "mfa_setup", "logout", "healthz", "readyz")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user
        if user.is_authenticated and not user.is_verified() and needs_mfa(user):
            if request.path not in {reverse(name) for name in self.allowed}:
                return redirect("mfa_verify")
        return self.get_response(request)
