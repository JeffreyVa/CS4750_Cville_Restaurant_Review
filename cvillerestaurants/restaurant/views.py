from django.shortcuts import render


def restaurant_page(request):
    restaurant = {
        "name": "Test Restaurant",
        "description": "A temporary restaurant for testing.",
        "address": "123 Main Street",
    }

    return render(
        request,
        "restaurant_page.html",
        {"restaurant": restaurant},
    )