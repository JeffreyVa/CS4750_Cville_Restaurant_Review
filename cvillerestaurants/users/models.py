from django.conf import settings
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager

# Create your models here.
class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser):
    id = models.AutoField(primary_key=True, db_column="u_id")
    first_name = models.CharField(max_length=100, db_column="f_name")
    last_name = models.CharField(max_length=100, db_column="l_name")
    email = models.EmailField(max_length=255, unique=True)
    u_photo = models.CharField(max_length=500, blank=True, null=True)
    is_mod = models.BooleanField(default=False)
    is_banned = models.BooleanField(default=False)
    bio = models.TextField(blank=True, null=True)
    is_superuser = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def get_short_name(self):
        return self.first_name or self.email

    def has_perm(self, perm, obj=None):
        return self.is_superuser

    def has_module_perms(self, app_label):
        return self.is_superuser

    class Meta:
        db_table = "user"
        managed = False


class Moderation(models.Model):
    banned_user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column="banned_id",
        primary_key=True,
        related_name="moderation_record",
    )
    moderator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column="mod_id",
        related_name="bans_issued",
    )

    class Meta:
        db_table = "moderates"
        managed = False


class UserPreference(models.Model):
    pk = models.CompositePrimaryKey("user", "cuisine")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column="u_id",
        related_name="cuisine_preferences",
    )
    cuisine = models.CharField(max_length=100, db_column="u_cuisine")

    class Meta:
        db_table = "user_preferences"
        managed = False