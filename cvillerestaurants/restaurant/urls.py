from django.urls import path
from . import views

app_name = "restaurant"

urlpatterns = [
    path("<int:r_id>/", views.restaurant_page, name="restaurant"),
]