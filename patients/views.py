
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Patient
from .serializers import PatientSerializer


class PatientViewSet(viewsets.ModelViewSet):

    serializer_class = PatientSerializer

    permission_classes = [IsAuthenticated]

    # Retrieve only patients created by the logged-in user
    def get_queryset(self):

        return Patient.objects.filter(
            created_by=self.request.user
        ).order_by("-created_at")

    # Automatically assign the logged-in user
    def perform_create(self, serializer):

        serializer.save(
            created_by=self.request.user
        )
