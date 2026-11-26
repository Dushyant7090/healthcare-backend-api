
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager


# Custom manager for email-based user creation
class UserManager(BaseUserManager):

    use_in_migrations = True

    def create_user(self, email, name, password=None, **extra_fields):

        if not email:
            raise ValueError("Email address is required")

        if not name:
            raise ValueError("Name is required")

        email = self.normalize_email(email)

        user = self.model(
            email=email,
            name=name,
            **extra_fields
        )

        user.set_password(password)

        user.save(using=self._db)

        return user

    def create_superuser(self, email, name, password=None, **extra_fields):

        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True")

        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True")

        return self.create_user(
            email,
            name,
            password,
            **extra_fields
        )


# Custom User model
class User(AbstractUser):

    # Remove the default username field
    username = None

    # Custom fields
    name = models.CharField(max_length=150)

    email = models.EmailField(unique=True)

    # Email will be used for authentication
    USERNAME_FIELD = "email"

    REQUIRED_FIELDS = ["name"]

    # Attach custom manager
    objects = UserManager()

    def __str__(self):
        return self.email
