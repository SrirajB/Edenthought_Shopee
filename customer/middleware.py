from django.shortcuts import redirect

class LoginRequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path in ['/add_to_cart/', '/wishlist/', '/buy_now/'] and not request.user.is_authenticated:
            return redirect('customer:login')
        response = self.get_response(request)
        return response
