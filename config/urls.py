
from django.contrib import admin
from django.urls import path, include


urlpatterns = [

    path("admin/", admin.site.urls),

    # Authentication APIs
    path(
        "api/auth/",
        include("accounts.urls")
    ),

    # Patient APIs
    path(
        "api/patients/",
        include("patients.urls")
    ),

    # Doctor APIs
    path(
        "api/doctors/",
        include("doctors.urls")
    ),

    # Patient-Doctor Mapping APIs
    path(
        "api/mappings/",
        include("mappings.urls")
    ),

]
