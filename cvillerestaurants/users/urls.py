from django.urls import path

from . import views

urlpatterns = [
    path("", views.my_profile, name="myprofile"),
    path("<int:u_id>/", views.user_profile, name="user_profile"),
    path("edit/", views.edit_profile, name="edit_profile"),
    path("preferences/", views.edit_preferences, name="edit_preferences"),
    path("reviews/<int:r_id>/edit/", views.edit_review, name="edit_review"),
    path("reviews/<int:r_id>/delete/", views.remove_review, name="delete_review"),
    path("moderation/", views.moderation, name="moderation"),
    path("<int:u_id>/ban/", views.ban_user, name="ban_user"),
    path("<int:u_id>/unban/", views.unban_user, name="unban_user"),
]
