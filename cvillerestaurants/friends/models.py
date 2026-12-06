from django.conf import settings
from django.db import models


class FriendsWith(models.Model):
    pk = models.CompositePrimaryKey("user_1", "user_2")

    user_1 = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column="u1_id",
        related_name="friendships_started",
    )
    user_2 = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column="u2_id",
        related_name="friendships_received",
    )
    date_of_friendship = models.DateField(
        db_column="date_of_friendship",
    )

    class Meta:
        db_table = "friends_with"
        managed = False

class FriendRequest(models.Model):
    pk = models.CompositePrimaryKey("sender", "recipient")

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column="sender_id",
        related_name="friend_requests_sent",
    )
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column="recipient_id",
        related_name="friend_requests_received",
    )

    class Meta:
        db_table = "friend_requests"
        managed = False