from django.contrib.auth.models import User
from rest_framework import serializers
from .models import UploadSummary

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'password']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password']
        )
        return user

class UploadSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = UploadSummary
        # Include table_data in the response
        fields = ['id', 'file_name', 'uploaded_at', 'summary_data', 'table_data']