from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('add/', views.add_website, name='add_website'),
    path('remove/<int:pk>/', views.remove_website, name='remove_website'),
    path('check/<int:pk>/', views.check_now, name='check_now'),
    path('check-all/', views.check_all_now, name='check_all_now'),
    path('detail/<int:pk>/', views.site_detail, name='site_detail'),
    path('api/response-times/<int:pk>/', views.response_time_data, name='response_time_data'),
]
