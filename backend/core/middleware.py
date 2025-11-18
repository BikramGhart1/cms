from utils.globalHelper import dd
from django.utils.deprecation import MiddlewareMixin

class DDMiddleware(MiddlewareMixin):
    def process_request(self, request):
        # Import the dd function here to ensure it's available globally
        globals()["dd"] = dd
        return None

    def process_response(self, request, response):
        return response
