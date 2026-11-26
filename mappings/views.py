
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from patients.models import Patient
from .models import PatientDoctorMapping
from .serializers import PatientDoctorMappingSerializer


# List all mappings and create a new mapping
class MappingListCreateView(APIView):

    permission_classes = [IsAuthenticated]

    # GET /api/mappings/
    def get(self, request):

        mappings = PatientDoctorMapping.objects.filter(
            patient__created_by=request.user
        ).select_related(
            "patient",
            "doctor"
        )

        serializer = PatientDoctorMappingSerializer(
            mappings,
            many=True
        )

        return Response(serializer.data)

    # POST /api/mappings/
    def post(self, request):

        serializer = PatientDoctorMappingSerializer(
            data=request.data,
            context={"request": request}
        )

        if serializer.is_valid():

            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# Retrieve patient mappings and delete a mapping
class MappingDetailDeleteView(APIView):

    permission_classes = [IsAuthenticated]

    # GET /api/mappings/<patient_id>/
    def get(self, request, pk):

        patient = get_object_or_404(
            Patient,
            pk=pk,
            created_by=request.user
        )

        mappings = PatientDoctorMapping.objects.filter(
            patient=patient
        ).select_related(
            "patient",
            "doctor"
        )

        serializer = PatientDoctorMappingSerializer(
            mappings,
            many=True
        )

        return Response(serializer.data)

    # DELETE /api/mappings/<mapping_id>/
    def delete(self, request, pk):

        mapping = get_object_or_404(
            PatientDoctorMapping,
            pk=pk,
            patient__created_by=request.user
        )

        mapping.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )
