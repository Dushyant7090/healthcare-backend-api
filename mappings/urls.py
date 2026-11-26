
from django.urls import path

from .views import (
    MappingListCreateView,
    MappingDetailDeleteView
)


urlpatterns = [

    # GET all mappings
    # POST create mapping
    path(
        "",
        MappingListCreateView.as_view(),
        name="mapping-list-create"
    ),

    # GET patient mappings
    # DELETE mapping by ID
    path(
        "<int:pk>/",
        MappingDetailDeleteView.as_view(),
        name="mapping-detail-delete"
    ),

]
