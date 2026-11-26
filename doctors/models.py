
from django.db import models
from django.core.validators import RegexValidator


class Doctor(models.Model):

    # Basic doctor information
    name = models.CharField(max_length=150)

    specialization = models.CharField(max_length=100)

    email = models.EmailField(unique=True)

    phone = models.CharField(
        max_length=20,
        validators=[
            RegexValidator(
                regex=r"^\+?[0-9\s().-]{7,20}$",
                message="Enter a valid phone number."
            )
        ]
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.specialization}"
