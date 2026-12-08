from django.utils import translation


class AdminLanguageMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith("/bGkqGUKDQhLvilxtZQhOBjMFlMkMNuBhJJMrINKt/"):
            with translation.override("en"):
                response = self.get_response(request)
            return response

        return self.get_response(request)