# browser/views.py
from django.db.models import Avg, Count, F, OuterRef, Subquery
from django.shortcuts import render
from restaurant.models import Restaurant, RestaurantPhoto

SORTS = {
    "rating_desc": [F("avg_rating").desc(nulls_last=True)],
    "rating_asc": [F("avg_rating").asc(nulls_last=True)],
    "reviews": ["-review_count"],
    "name": ["r_name"],
}


def browse(request):
    query = request.GET.get("q", "").strip()
    prices = request.GET.getlist("price")
    min_rating = request.GET.get("rating", "")
    sort = request.GET.get("sort", "rating_desc")

    first_photo = RestaurantPhoto.objects.filter(
        restaurant=OuterRef("pk")
    ).values("r_photo")[:1]

    restaurants = Restaurant.objects.annotate(
        avg_rating=Avg("review__rating"),
        review_count=Count("review__rating"),
        photo=Subquery(first_photo),
    )

    if query:
        restaurants = restaurants.filter(r_name__icontains=query)
    if prices:
        restaurants = restaurants.filter(price_range__in=prices)
    if min_rating.isdigit() and int(min_rating) > 0:
        restaurants = restaurants.filter(avg_rating__gte=int(min_rating))

    restaurants = restaurants.order_by(*SORTS.get(sort, SORTS["rating_desc"]), "r_name")

    return render(request, "browse.html", {
        "restaurants": restaurants,
        "query": query,
        "prices": prices,
        "min_rating": min_rating,
        "sort": sort,
    })
