from django.shortcuts import render
from rest_framework.response import Response
from accounts.serializer import CustomUserSerializer
from rest_framework import viewsets

# Create your views here.
class CustomUserViewSet(viewsets.APIView):
    def get(self, request):
        user = request.user

        serializer = CustomUserSerializer(user)
        return Response(serializer.data)

    def patch(self, request):
        user = request.user
        serializer = CustomUserSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)