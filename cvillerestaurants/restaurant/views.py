# views.py
from datetime import date

from django.db.models import Avg, Count
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import OperationalError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ReviewForm
from .models import Restaurant, Review

DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday",
             "Friday", "Saturday", "Sunday"]


def _restaurant_page_context(restaurant, user, review_form=None):
    stats = restaurant.review_set.aggregate(
        avg_rating=Avg("rating"),
        review_count=Count("rating"),
    )
    reviews = (
        restaurant.review_set.select_related("user")
        .annotate(user_review_count=Count("user__review"))
        .order_by("-date")
    )
    user_review = (
        reviews.filter(user=user).first()
        if user.is_authenticated
        else None
    )
    hours = sorted(
        restaurant.restauranthours_set.all(),
        key=lambda h: DAY_ORDER.index(h.hours_day),
    )

    if review_form is None:
        review_form = ReviewForm(initial={
            "rating": user_review.rating if user_review else None,
            "comment": user_review.comment if user_review else "",
        })

    return {
        "restaurant": restaurant,
        "location": restaurant.restaurantlocation_set.first(),
        "photos": restaurant.restaurantphoto_set.all(),
        "hours": hours,
        "reviews": reviews,
        "avg_rating": stats["avg_rating"],
        "review_count": stats["review_count"],
        "user_review": user_review,
        "review_form": review_form,
    }


def restaurant_page(request, r_id):
    restaurant = get_object_or_404(Restaurant, pk=r_id)
    return render(
        request,
        "restaurant_page.html",
        _restaurant_page_context(restaurant, request.user),
    )


@login_required
@require_POST
def write_review(request, r_id):
    restaurant = get_object_or_404(Restaurant, pk=r_id)

    if request.user.is_banned:
        messages.error(request, "Your account is banned, so you can't post or edit reviews.")
        return redirect("restaurant:restaurant", r_id=r_id)

    review_form = ReviewForm(request.POST)

    if review_form.is_valid():
        try:
            Review.objects.update_or_create(
                restaurant=restaurant,
                user=request.user,
                defaults={
                    "rating": review_form.cleaned_data["rating"],
                    "comment": review_form.cleaned_data["comment"].strip() or None,
                    "date": date.today(),
                },
            )
        except OperationalError as exc:
            if exc.args and exc.args[0] == 1644:
                messages.error(request, exc.args[1])
                return redirect("restaurant:restaurant", r_id=r_id)
            raise
        messages.success(request, "Your review has been saved.")
        return redirect("restaurant:restaurant", r_id=r_id)

    return render(
        request,
        "restaurant_page.html",
        {
            **_restaurant_page_context(restaurant, request.user, review_form),
            "show_review_form": True,
        },
    )



@login_required
@require_POST
def delete_review(request, r_id):
    restaurant = get_object_or_404(Restaurant, pk=r_id)
    deleted_count, _ = Review.objects.filter(
        restaurant=restaurant,
        user=request.user,
    ).delete()

    if deleted_count:
        messages.success(request, "Your review has been deleted.")
    else:
        messages.error(request, "Your review could not be found.")

    return redirect("restaurant:restaurant", r_id=r_id)

