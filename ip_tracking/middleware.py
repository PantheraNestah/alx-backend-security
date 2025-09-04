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

            # Check if geolocation data is in cache
            geolocation_data = cache.get(ip_address)

            if not geolocation_data:
                try:
                    # Get geolocation data and cache it for 24 hours
                    geolocation = IPGeolocation.objects.get_or_create(ip=ip_address)[0]
                    geolocation_data = {
                        'country': geolocation.country,
                        'city': geolocation.city,
                    }
                    cache.set(ip_address, geolocation_data, 60 * 60 * 24)
                except Exception:
                    # Handle cases where geolocation fails
                    geolocation_data = {'country': None, 'city': None}

            RequestLog.objects.create(
                ip_address=ip_address,
                path=request.path
                ,country=geolocation_data.get('country'),
                city=geolocation_data.get('city')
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