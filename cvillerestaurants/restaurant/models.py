from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Avg, Count

# Create your models here.

class Restaurant(models.Model):
    r_id = models.AutoField(primary_key=True)
    r_name = models.CharField(max_length=255)
    price_range = models.CharField(
        max_length=50,
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "restaurant"
        managed = False


class RestaurantPhoto(models.Model):
    r_photo = models.CharField(max_length=500, primary_key=True)
    restaurant = models.ForeignKey(
        "Restaurant", on_delete=models.CASCADE, db_column="r_id"
    )

    class Meta:
        db_table = "restaurant_photos"
        managed = False


class RestaurantLocation(models.Model):
    location = models.CharField(max_length=255, primary_key=True)
    restaurant = models.ForeignKey(
        "Restaurant", on_delete=models.CASCADE, db_column="r_id"
    )

    class Meta:
        db_table = "restaurant_location"
        managed = False


class RestaurantHours(models.Model):
    pk = models.CompositePrimaryKey("restaurant", "hours_day")
    restaurant = models.ForeignKey(
        "Restaurant", on_delete=models.CASCADE, db_column="r_id"
    )
    hours_day = models.CharField(
        max_length=9,
        choices=[
            ("Monday", "Monday"),
            ("Tuesday", "Tuesday"),
            ("Wednesday", "Wednesday"),
            ("Thursday", "Thursday"),
            ("Friday", "Friday"),
            ("Saturday", "Saturday"),
            ("Sunday", "Sunday"),
        ],
    )
    hours_open_hour = models.TimeField()
    hours_close_hour = models.TimeField()

    class Meta:
        db_table = "restaurant_hours"
        managed = False


class Review(models.Model):
    pk = models.CompositePrimaryKey("restaurant", "user")
    restaurant = models.ForeignKey(
        "Restaurant", on_delete=models.CASCADE, db_column="r_id"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, db_column="u_id"
    )
    comment = models.TextField(blank=True, null=True)
    rating = models.PositiveSmallIntegerField()
    date = models.DateField()

    class Meta:
        db_table = "reviews"
        managed = False