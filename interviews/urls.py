from django.urls import path
from . import views

app_name = 'interviews'

urlpatterns = [
    path('my-applications/', views.my_applications, name='my_applications'),
    path('schedule/', views.schedule, name='schedule'),
    path('management/', views.management, name='management'),
    path('', views.home, name='home'),
]
