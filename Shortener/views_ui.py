from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic.edit import CreateView
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .models import ShortURL
from .forms import ShortURLForm
from django.conf import settings
from django.contrib.auth import logout
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.contrib.auth import login
import secrets
import string

# Utility functions for generating short keys
ALPHABET = string.digits + string.ascii_lowercase + string.ascii_uppercase
def random_key(length=6):
    return ''.join(secrets.choice(ALPHABET) for _ in range(length))

# base62 encoder used as fallback
ALPHABET_BASE62 = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
BASE = len(ALPHABET_BASE62)
def base62_encode(num: int) -> str:
    if num == 0:
        return ALPHABET_BASE62[0]
    arr = []
    while num:
        num, rem = divmod(num, BASE)
        arr.append(ALPHABET_BASE62[rem])
    return ''.join(reversed(arr))

@login_required
def short_list(request):
    all_urls = ShortURL.objects.filter(created_by=request.user).order_by('-created_at')
    paginator = Paginator(all_urls, 2)

    page = request.GET.get('page')
    try:
        urls = paginator.page(page)
    except PageNotAnInteger:
        urls = paginator.page(1)
    except EmptyPage:
        urls = paginator.page(paginator.num_pages)

    return render(request, 'shortener/list.html', {'urls': urls, 'BACKEND_URL': settings.BACKEND_URL})

class ShortURLCreateView(LoginRequiredMixin, CreateView):
    model = ShortURL
    form_class = ShortURLForm
    template_name = 'shortener/form.html'
    success_url = reverse_lazy('short_list')

    def form_valid(self, form):
        created_by = self.request.user
        desired_alias = form.cleaned_data.get('short_key')
        if desired_alias:
            if ShortURL.objects.filter(short_key=desired_alias).exists():
                form.add_error('short_key', 'Alias already taken')
                return self.form_invalid(form)
            
            form.instance.short_key = desired_alias
            form.instance.custom_alias = True
        else:
            for _ in range(5):
                key = random_key(6)
                if not ShortURL.objects.filter(short_key=key).exists():
                    form.instance.short_key = key
                    break
            else:
                with transaction.atomic():
                    temp_obj = form.save(commit=False)
                    temp_obj.created_by = created_by
                    temp_obj.short_key = 'temp'
                    temp_obj.save()
                    key = base62_encode(temp_obj.id)
                    temp_obj.short_key = key
                    temp_obj.save(update_fields=['short_key'])
                    messages.success(self.request, "Short URL created successfully!")
                    return super(CreateView, self).form_valid(form)

        form.instance.created_by = created_by
        messages.success(self.request, "Short URL created successfully!")
        return super().form_valid(form)

@login_required
def short_edit(request, pk):
    url = get_object_or_404(ShortURL, pk=pk, created_by=request.user)
    form = ShortURLForm(request.POST or None, instance=url)
    if form.is_valid():
        form.save()
        messages.success(request, "Updated successfully!")
        return redirect('short_list')
    return render(request, 'shortener/form.html', {'form': form})

@login_required
def short_delete(request, pk):
    url = get_object_or_404(ShortURL, pk=pk, created_by=request.user)
    if request.method == 'POST':
        url.delete()
        messages.success(request, "Deleted successfully!")
        return redirect('short_list')
    return render(request, 'shortener/confirm_delete.html', {'url': url})


def home_redirect(request):
    if request.user.is_authenticated:
        return redirect('short_list')
    return redirect('login')

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful.")
            return redirect('home') # Redirect to home or a success page
    else:
        form = UserCreationForm()
    return render(request, 'registration/registration.html', {'form': form})


