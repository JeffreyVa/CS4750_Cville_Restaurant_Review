# views.py
from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404, render

from .models import Restaurant

DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday",
             "Friday", "Saturday", "Sunday"]


def restaurant_page(request, r_id):
    restaurant = get_object_or_404(Restaurant, pk=r_id)

    stats = restaurant.review_set.aggregate(
        avg_rating=Avg("rating"),
        review_count=Count("rating"),
    )
    reviews = restaurant.review_set.select_related("user").order_by("-date")
    hours = sorted(
        restaurant.restauranthours_set.all(),
        key=lambda h: DAY_ORDER.index(h.hours_day),
    )

    return render(request, "restaurant_page.html", {
        "restaurant": restaurant,
        "location": restaurant.restaurantlocation_set.first(),
        "photos": restaurant.restaurantphoto_set.all(),
        "hours": hours,
        "reviews": reviews,
        "avg_rating": stats["avg_rating"],
        "review_count": stats["review_count"],
    })