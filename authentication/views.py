from django.shortcuts import render, redirect
from django.views import View
from django.contrib.auth.models import User
from django.contrib import auth
from django.contrib import messages
from django.contrib.auth import login, logout
from .forms import UserRegistrationForm

# Create your views here.\


class LogoutView(View):
    def get(self, request):
        logout(request)
        messages.success(request, "You're logged out!!")
        return redirect('login')


class LoginVew(View):
    def get(self, request):
        return render(request, 'authentication/login.html')

    def post(self, request):
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = auth.authenticate(username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, 'Login success')
            return redirect('index-course')
        else:
            messages.error(request, 'Invalid username or password')
            return redirect('login')


class RegisterView(View):
    def get(self, request):
        form = UserRegistrationForm()
        return render(request, 'registration/registration.html', {'form': form})

    def post(self, request):
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created successfully')
            return redirect('login')
        else:
            messages.error(request, 'Invalid form data')
            return redirect('register')
