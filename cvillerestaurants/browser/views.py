from django.db.models import Avg, Count
from django.shortcuts import render

from cuisines.models import RestaurantCuisine
from restaurant.models import Restaurant, RestaurantPhoto


CARD_COLORS = ["#db8c65", "#cb635b", "#9cc17f", "#e6a64a", "#f3c05a", "#b2639a"]


def browse(request):
    rows = list(
        Restaurant.objects.annotate(
            avg_rating=Avg("review__rating"),
            review_count=Count("review__rating"),
        )
        .values("r_id", "r_name", "price_range", "avg_rating", "review_count")
        .order_by("r_name")
    )
    restaurant_ids = [row["r_id"] for row in rows]

    cuisines = {}
    for r_id, cuisine in (
        RestaurantCuisine.objects.filter(restaurant_id__in=restaurant_ids)
        .order_by("restaurant_id", "cuisine")
        .values_list("restaurant_id", "cuisine")
    ):
        cuisines.setdefault(r_id, []).append(cuisine)

    photos = {}
    for r_id, photo in (
        RestaurantPhoto.objects.filter(restaurant_id__in=restaurant_ids)
        .order_by("restaurant_id", "r_photo")
        .values_list("restaurant_id", "r_photo")
    ):
        photos.setdefault(r_id, photo)

    restaurants = []
    for row in rows:
        avg_rating = row["avg_rating"]
        restaurants.append({
            "r_id": row["r_id"],
            "name": row["r_name"],
            "cuisine": ", ".join(cuisines.get(row["r_id"], [])),
            "price": row["price_range"],
            "rating": f"{float(avg_rating):.1f}" if avg_rating is not None else None,
            "reviews": row["review_count"],
            "photo": photos.get(row["r_id"]),
            "color": CARD_COLORS[row["r_id"] % len(CARD_COLORS)],
        })

    return render(
        request,
        "browse.html",
        {"restaurants": restaurants, "query": request.GET.get("q", "")},
    )
