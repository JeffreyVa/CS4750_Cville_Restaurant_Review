from django.shortcuts import render

from .data import load_profile_page_data


def my_profile(request):
    return render(request, "users/myprofile.html", {
        "profile_data": load_profile_page_data(request.user),
    })
