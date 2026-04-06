from django.urls import path
from .views import *

urlpatterns = [
    path('auth/register/', register),
    path('auth/login/', login),

    path('food/create/', create_food),
    path('food/all/', list_food),

    path('request/create/', request_food),
    path('request/accept/', accept_request),
    path('request/picked/', mark_picked),

    path('food/complete/', complete_donation),
    path('request/all/', list_requests),
]