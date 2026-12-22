from django.urls import path
from . import views

app_name = 'interviews'

urlpatterns = [
    path('template-demo/', views.template_demo, name='template_demo'),
    path('vacancy/add/', views.vacancy_add, name='vacancy_add'),
    path('vacancy/<int:pk>/delete/', views.vacancy_delete, name='vacancy_delete'),
    path('vacancy/<int:pk>/edit/', views.vacancy_edit, name='vacancy_edit'),
    path('vacancy/<int:pk>/', views.vacancy_detail, name='vacancy_detail'),
    path('my-applications/', views.my_applications, name='my_applications'),
    path('schedule/', views.schedule, name='schedule'),
    path('management/', views.management, name='management'),
    path('', views.home, name='home'),
]
