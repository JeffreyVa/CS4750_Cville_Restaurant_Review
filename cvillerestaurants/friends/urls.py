from django.urls import path

from . import views

urlpatterns = [
    path("", views.friends_list, name="friends"),
    path("add/", views.add_friend, name="add_friend"),
    path("remove/", views.remove_friend, name="remove_friend"),
    path("requests/", views.friend_requests, name="friend_requests"),
    path("requests/accept/", views.accept_friend_request, name="accept_friend_request"),
]
