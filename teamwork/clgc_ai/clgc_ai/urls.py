"""
URL configuration for clgc_ai project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from myapp import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home),
    path("home/", views.home),
    path("login/", views.login),
    path("register/", views.register),
    path("model1/", views.model1),
    path("model2/", views.model2),
    path("model3/", views.model3),
    path("model4/", views.model4),

    path("api/register/", views.register_user),
    path("api/check_username/", views.check_username_exists),
    path("api/check_phone/", views.check_phone_exists),
    path("api/login/", views.login_user),
    path("api/bottle_detect/", views.bottle_detect),
    path("api/bottle_video_detect/", views.bottle_video_detect),
    path("api/flower_detect/", views.flower_detect),
    path("api/flower_video_detect/", views.flower_video_detect),
]