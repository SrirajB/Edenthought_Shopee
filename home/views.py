from django.shortcuts import render, redirect
from django.contrib.auth import logout

def index(request):
    if request.user.is_authenticated:
        logout(request)
    return render(request, 'index.html')