
from django.shortcuts import render, redirect
from django.http import HttpResponseBadRequest, HttpResponseNotFound
from .models import Url
from django.contrib import messages

def home(request):
       if request.method == 'POST':
           long_url = request.POST.get('long_url')  # Form input name remains long_url
           if not long_url:
               messages.error(request, 'Please enter a valid URL')
               return render(request, 'core/home.html')
           
           try:
               # Ensure URL starts with http:// or https://
               if not long_url.startswith(('http://', 'https://')):
                   long_url = 'http://' + long_url
               
               # Check if URL already exists
               existing_url = Url.objects.filter(original_url=long_url).first()
               if existing_url:
                   short_url = request.build_absolute_uri(f'/{existing_url.short_code}')
                   return render(request, 'core/home.html', {'short_url': short_url, 'urls': Url.objects.all().order_by('-created_at')})
               
               # Create new shortened URL
               url = Url(original_url=long_url)
               while True:
                   try:
                       url.save()
                       break
                   except:
                       url.short_code = Url.generate_short_code()
               
               short_url = request.build_absolute_uri(f'/{url.short_code}')
               return render(request, 'core/home.html', {'short_url': short_url, 'urls': Url.objects.all().order_by('-created_at')})
           
           except Exception as e:
               messages.error(request, 'Failed to shorten URL. Please try again.')
               return render(request, 'core/home.html', {'urls': Url.objects.all().order_by('-created_at')})
       
       return render(request, 'core/home.html', {'urls': Url.objects.all().order_by('-created_at')})

def redirect_url(request, short_code):
       try:
           url = Url.objects.get(short_code=short_code)
           return redirect(url.original_url)
       except Url.DoesNotExist:
           return HttpResponseNotFound('URL not found')
