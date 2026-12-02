from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404, render

from .models import (
    Restaurant,
    RestaurantHours,
    RestaurantLocation,
    RestaurantPhoto,
    Review,
)


def restaurant_page(request, r_id):
    restaurant = get_object_or_404(
        Restaurant.objects.annotate(
            avg_rating=Avg("review__rating"),
            review_count=Count("review"),
        ),
        r_id=r_id,
    )

    return render(
        request,
        "restaurant_page.html",
        {
            "restaurant": restaurant,
            "photos": RestaurantPhoto.objects.filter(
                restaurant=restaurant
            ).order_by("r_photo"),
            "locations": RestaurantLocation.objects.filter(
                restaurant=restaurant
            ).order_by("location"),
            "hours": RestaurantHours.objects.filter(
                restaurant=restaurant
            ).order_by("hours_day"),
            "reviews": (
                Review.objects.filter(restaurant=restaurant)
                .select_related("user")
                .order_by("-date")
            ),
        },
    )