from django.utils.cache import add_never_cache_headers


class NoCacheForUsersMiddleware:
    """Pages shown to a logged-in user are never cached, so the browser's Back button
    can't redisplay private data after logout."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.user.is_authenticated:
            add_never_cache_headers(response)
        return response
