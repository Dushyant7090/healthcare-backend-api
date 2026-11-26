
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Doctor
from .serializers import DoctorSerializer


class DoctorViewSet(viewsets.ModelViewSet):

    queryset = Doctor.objects.all().order_by("name")

    serializer_class = DoctorSerializer

    permission_classes = [IsAuthenticated]
