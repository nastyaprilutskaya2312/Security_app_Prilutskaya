from django.contrib import admin
from django.urls import path
from tasks import views
from tasks.metrics import metrics_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index),
    path('integrity/', views.integrity_dashboard),
    path('metrics/', metrics_view),  # Добавьте эту строку
]
