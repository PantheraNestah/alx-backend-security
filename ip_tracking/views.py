from django.shortcuts import render
from django.http import JsonResponse
from ratelimit.decorators import ratelimit

# Create your views here.

def get_ratelimit_group(request):
    """
    Dynamically determine the rate limit group based on authentication status.
    """
    if request.user.is_authenticated:
        return 'login_authenticated'
    return 'login_anonymous'

@ratelimit(group=get_ratelimit_group, key='ip', rate=None, method='POST', block=True)
def sensitive_login_view(request):
    """
    A dummy view to simulate a login endpoint.
    """

    if request.method == 'POST':
        # In a real application, you would have authentication logic here.
        return JsonResponse({'status': 'success', 'message': 'Login successful!'})
    return JsonResponse({'status': 'info', 'message': 'Please use POST to log in.'})
