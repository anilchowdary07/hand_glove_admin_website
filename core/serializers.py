from rest_framework import serializers
from core.models import (
    User, MedicalProfile, HandScan, Measurement,
    Order, GestureProfile, Feedback, SOSAlert, Shipment
)


class MedicalProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = MedicalProfile
        fields = '__all__'
        read_only_fields = ['user']


class HandScanSerializer(serializers.ModelSerializer):
    class Meta:
        model = HandScan
        fields = '__all__'
        read_only_fields = ['reviewed_by', 'reviewed_at']


class MeasurementSerializer(serializers.ModelSerializer):
    source_display = serializers.CharField(source='get_source_display', read_only=True)

    class Meta:
        model = Measurement
        fields = '__all__'


class ShipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shipment
        fields = '__all__'


class OrderSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    shipment = ShipmentSerializer(read_only=True)

    class Meta:
        model = Order
        fields = '__all__'
        read_only_fields = ['order_number']


class GestureProfileSerializer(serializers.ModelSerializer):
    gesture_type_display = serializers.CharField(source='get_gesture_type_display', read_only=True)

    class Meta:
        model = GestureProfile
        fields = '__all__'


class FeedbackSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Feedback
        fields = '__all__'
        read_only_fields = ['responded_by', 'resolved_at']


class SOSAlertSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)

    class Meta:
        model = SOSAlert
        fields = '__all__'
        read_only_fields = ['resolved_by', 'resolved_at']


class UserSerializer(serializers.ModelSerializer):
    medical_profile = MedicalProfileSerializer(read_only=True)
    total_orders = serializers.IntegerField(read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'phone', 'date_of_birth', 'hand_preference', 'avatar',
            'address', 'city', 'state', 'country', 'pincode',
            'is_active', 'created_at', 'medical_profile', 'total_orders',
        ]
        read_only_fields = ['id', 'created_at']


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = [
            'username', 'email', 'password', 'first_name', 'last_name',
            'phone', 'date_of_birth', 'hand_preference',
        ]

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user
