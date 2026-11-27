from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from . import data


@login_required
def my_profile(request):
    return render(request, "users/myprofile.html", {
        "profile_data": data.load_profile_page_data(request.user),
    })


def _error(message, status=400):
    return JsonResponse({"error": message}, status=status)


@login_required
@require_POST
def edit_profile(request):
    f_name = request.POST.get("f_name", "").strip()
    l_name = request.POST.get("l_name", "").strip()
    u_photo = request.POST.get("u_photo", "").strip()
    bio = request.POST.get("bio", "").strip()

    if not f_name or not l_name:
        return _error("First and last name are required.")
    if len(f_name) > 100 or len(l_name) > 100:
        return _error("Names must be 100 characters or fewer.")
    if len(u_photo) > 500:
        return _error("Photo URL must be 500 characters or fewer.")

    return JsonResponse({"user": data.update_profile(request.user, f_name, l_name, u_photo, bio)})


@login_required
@require_POST
def edit_review(request, r_id):
    try:
        rating = int(request.POST.get("rating", ""))
    except ValueError:
        return _error("Rating must be a number.")
    if not 1 <= rating <= 5:
        return _error("Rating must be between 1 and 5.")
    comment = request.POST.get("comment", "").strip()

    review = data.update_review(request.user, r_id, rating, comment)
    if review is None:
        return _error("Review not found.", status=404)
    return JsonResponse({"review": review})


@login_required
@require_POST
def remove_review(request, r_id):
    if not data.delete_review(request.user, r_id):
        return _error("Review not found.", status=404)
    return JsonResponse({"ok": True})
