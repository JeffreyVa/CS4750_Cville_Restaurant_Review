"""Data access for the Cuisines page.

Everything the page reads from the database goes through
load_cuisines_page_data(). The keys returned are the schema's column names,
so the view and template don't depend on how the queries are written.
"""
from django.db.models import Avg, Count

from restaurant.models import Restaurant, RestaurantPhoto
from .models import RestaurantCuisine


def _first_photo_by_restaurant():
    """Map r_id -> one photo URL (alphabetically first) for that restaurant."""
    photos = {}
    for r_id, url in (RestaurantPhoto.objects
                      .order_by("restaurant_id", "r_photo")
                      .values_list("restaurant_id", "r_photo")):
        photos.setdefault(r_id, url)
    return photos


def load_cuisines_page_data(user):
    """Return (me, rows) for the given logged-in user.

    me:   the User row -> u_id, f_name, l_name, email, u_photo
    rows: one row per (cuisine, restaurant) pair -> cuisine, r_id, r_name,
          price_range, r_photo, avg_rating (None if no reviews), num_reviews
    """
    me = {
        "u_id": user.id,
        "f_name": user.first_name,
        "l_name": user.last_name,
        "email": user.email,
        "u_photo": user.u_photo,
    }

    # Rating stats per restaurant, computed once rather than per cuisine row.
    stats = {
        r["r_id"]: r
        for r in Restaurant.objects
        .annotate(avg_rating=Avg("review__rating"),
                  num_reviews=Count("review__rating"))
        .values("r_id", "r_name", "price_range", "avg_rating", "num_reviews")
    }
    photos = _first_photo_by_restaurant()

    rows = []
    for cuisine, r_id in RestaurantCuisine.objects.values_list("cuisine", "restaurant_id"):
        r = stats.get(r_id)
        if r is None:
            continue
        avg = r["avg_rating"]
        rows.append({
            "cuisine": cuisine,
            "r_id": r_id,
            "r_name": r["r_name"],
            "price_range": r["price_range"],
            "r_photo": photos.get(r_id),
            # MySQL returns AVG as Decimal; the view does float math on it.
            "avg_rating": float(avg) if avg is not None else None,
            "num_reviews": r["num_reviews"],
        })
    return me, rows
