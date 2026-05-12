from django.urls import path
from . import views

urlpatterns = [
    path('', views.trip_list, name='trip_list'),
    path('print/', views.trip_print, name='trip_print'),
    path('create/', views.trip_create, name='trip_create'),
    path('<int:pk>/', views.trip_detail, name='trip_detail'),
    path('<int:pk>/assign/', views.assign_driver, name='assign_driver'),
    path('<int:pk>/status/', views.update_trip_status, name='update_trip_status'),
    path('<int:pk>/progress/', views.update_driver_progress, name='update_driver_progress'),
    path('<int:pk>/delete/', views.trip_delete, name='trip_delete'),
]