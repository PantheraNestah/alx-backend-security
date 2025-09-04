from django.http import HttpResponseForbidden
from .models import RequestLog, BlockedIP

class IPLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Get the user's IP address from the request
        ip_address = self.get_client_ip(request)

        # Check if the IP is blacklisted
        if BlockedIP.objects.filter(ip_address=ip_address).exists():
            return HttpResponseForbidden("<h1>Forbidden</h1>Your IP address has been blocked.") # [1, 2, 3]

        # Log the request details to the database
        if ip_address:
            RequestLog.objects.create(
                ip_address=ip_address,
                path=request.path
            )

        response = self.get_response(request)
        return response

    def get_client_ip(self, request):
        """
        Get the client's IP address from the request.
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip