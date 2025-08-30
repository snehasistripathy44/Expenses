from rest_framework import serializers
from .models import *
from django.contrib.auth.models import User

"""for serializers of models"""
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password')
        extra_kwargs = {
            'password': {'write_only': True}  # don’t expose password in API response
        }

    def create(self, validated_data):
        # Use Django’s built-in create_user to hash password
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email'),
            password=validated_data['password']
        )
        return user

class ExpenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Expense
        fields = "__all__"
