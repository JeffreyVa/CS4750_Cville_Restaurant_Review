"""Data access for the My Profile page.

Everything the page reads from the database goes through
load_profile_page_data(); everything it writes goes through the update_* /
delete_* functions below. The keys used are the schema's column names, so
the view and template don't depend on how the queries are written.
"""
from datetime import date

from django.db import transaction
from django.db.models import Q

from cuisines.models import RestaurantCuisine
from friends.models import FriendsWith
from restaurant.models import RestaurantPhoto, Review
from .models import UserPreference


def _user_row(user):
    return {
        "u_id": user.id,
        "f_name": user.first_name,
        "l_name": user.last_name,
        "email": user.email,
        "u_photo": user.u_photo,
        "is_mod": user.is_mod,
        "is_banned": user.is_banned,
        "bio": user.bio,
    }


def _review_row(review, photos):
    r = review.restaurant
    return {
        "r_id": r.r_id,
        "r_name": r.r_name,
        "price_range": r.price_range,
        "r_photo": photos.get(r.r_id),
        "rating": review.rating,
        "comment": review.comment,
        "date": review.date,
    }


def _photos_for(r_ids):
    """Map r_id -> one photo URL (alphabetically first) for those restaurants."""
    photos = {}
    for r_id, url in (RestaurantPhoto.objects
                      .filter(restaurant_id__in=r_ids)
                      .order_by("restaurant_id", "r_photo")
                      .values_list("restaurant_id", "r_photo")):
        photos.setdefault(r_id, url)
    return photos


def load_profile_page_data(user):
    """Return a dict with everything the My Profile page shows.

    user:        the User row -> u_id, f_name, l_name, email, u_photo,
                 is_mod, is_banned, bio
    preferences: cuisine names from user_preferences
    friends:     User rows for that user's friends, each also carrying
                 date_of_friendship from friends_with
    reviews:     that user's reviews joined with restaurant -> r_id, r_name,
                 price_range, r_photo, rating, comment, date
    """
    preferences = list(
        UserPreference.objects.filter(user=user)
        .order_by("cuisine")
        .values_list("cuisine", flat=True)
    )

    # A friendship is stored once, with the user in either column.
    friends = []
    for fw in (FriendsWith.objects
               .filter(Q(user_1=user) | Q(user_2=user))
               .select_related("user_1", "user_2")):
        other = fw.user_2 if fw.user_1_id == user.id else fw.user_1
        friends.append({
            "u_id": other.id,
            "f_name": other.first_name,
            "l_name": other.last_name,
            "u_photo": other.u_photo,
            "date_of_friendship": fw.date_of_friendship,
        })

    reviews = list(Review.objects.filter(user=user).select_related("restaurant"))
    photos = _photos_for([rv.restaurant_id for rv in reviews])

    return {
        "user": _user_row(user),
        "preferences": preferences,
        "friends": friends,
        "reviews": [_review_row(rv, photos) for rv in reviews],
    }


def update_profile(user, f_name, l_name, u_photo, bio):
    """Save the editable profile fields and return the updated User row."""
    user.first_name = f_name
    user.last_name = l_name
    user.u_photo = u_photo or None
    user.bio = bio or None
    user.save(update_fields=["first_name", "last_name", "u_photo", "bio"])
    return _user_row(user)


def update_review(user, r_id, rating, comment):
    """Update this user's review of r_id. Returns the updated review row, or
    None if the user has no review for that restaurant."""
    updated = Review.objects.filter(user=user, restaurant_id=r_id).update(
        rating=rating, comment=comment or None, date=date.today(),
    )
    if not updated:
        return None
    review = Review.objects.select_related("restaurant").get(user=user, restaurant_id=r_id)
    return _review_row(review, _photos_for([r_id]))


def delete_review(user, r_id):
    """Delete this user's review of r_id. Returns True if one was deleted."""
    deleted, _ = Review.objects.filter(user=user, restaurant_id=r_id).delete()
    return deleted > 0


def cuisine_options(user):
    """Cuisines this user can pick: every cuisine any restaurant has, plus any
    the user already saved, so an older preference is never silently dropped."""
    options = set(RestaurantCuisine.objects.values_list("cuisine", flat=True))
    options.update(
        UserPreference.objects.filter(user=user).values_list("cuisine", flat=True)
    )
    return sorted(options, key=str.lower)


def update_preferences(user, cuisines):
    """Make the user's favorite cuisines exactly `cuisines` (a set of names).

    Deletes the ones that were unchecked and inserts the new ones, in one
    transaction, only for this user. Returns the saved list, sorted.
    """
    with transaction.atomic():
        current = set(
            UserPreference.objects.filter(user=user).values_list("cuisine", flat=True)
        )
        UserPreference.objects.filter(user=user, cuisine__in=current - cuisines).delete()
        for cuisine in sorted(cuisines - current):
            UserPreference.objects.get_or_create(user=user, cuisine=cuisine)
    return sorted(cuisines, key=str.lower)
