from django.db import models

# Create your models here.
class RestaurantCuisine(models.Model):
    pk = models.CompositePrimaryKey("restaurant", "cuisine")
    restaurant = models.ForeignKey(
        "restaurant.Restaurant",
        on_delete=models.CASCADE,
        db_column="r_id",
    )
    cuisine = models.CharField(
        max_length=100,
        db_column="r_cuisine",
    )

    class Meta:
        db_table = "restaurant_cuisine"
        managed = False