from django.urls import path
from . import views

app_name = "restaurant"

urlpatterns = [
    path("<int:r_id>/", views.restaurant_page, name="restaurant"),
    path("<int:r_id>/reviews/write/", views.write_review, name="write_review"),
    path("<int:r_id>/reviews/delete/", views.delete_review, name="delete_review"),
]