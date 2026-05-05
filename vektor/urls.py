from django.urls import path
from . import views

urlpatterns = [
    path('', views.kalkulator_vektor, name='kalkulator_vektor'),
]