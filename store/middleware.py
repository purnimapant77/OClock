from .models import WebsiteVisit


class WebsiteVisitMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if (
            request.method == 'GET'
            and response.status_code == 200
            and not request.path.startswith(('/admin/', '/static/', '/media/'))
            and request.path != '/sitemap.xml'
        ):
            WebsiteVisit.objects.create(page=request.path)

        return response