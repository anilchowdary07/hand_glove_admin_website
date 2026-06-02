from django.contrib import admin
from core.models import (
    User, MedicalProfile, HandScan, Measurement,
    Order, GestureProfile, Feedback, SOSAlert, Shipment
)


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'hand_preference', 'is_active', 'created_at']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    list_filter = ['hand_preference', 'is_active', 'is_staff']


@admin.register(MedicalProfile)
class MedicalProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'blood_group', 'disability_type', 'created_at']
    search_fields = ['user__username', 'user__email']


@admin.register(HandScan)
class HandScanAdmin(admin.ModelAdmin):
    list_display = ['user', 'angle_index', 'status', 'scan_session_id', 'created_at']
    list_filter = ['status', 'angle_index']


@admin.register(Measurement)
class MeasurementAdmin(admin.ModelAdmin):
    list_display = ['user', 'source', 'confidence_score', 'is_calibrated', 'created_at']
    list_filter = ['source', 'is_calibrated']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'user', 'status', 'hand', 'total_amount', 'created_at']
    list_filter = ['status', 'hand']
    search_fields = ['order_number', 'user__username']


@admin.register(GestureProfile)
class GestureProfileAdmin(admin.ModelAdmin):
    list_display = ['gesture_name', 'gesture_type', 'mapped_action', 'user', 'is_active']
    list_filter = ['gesture_type', 'is_active']


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ['subject', 'user', 'category', 'status', 'created_at']
    list_filter = ['category', 'status']


@admin.register(SOSAlert)
class SOSAlertAdmin(admin.ModelAdmin):
    list_display = ['user', 'is_resolved', 'created_at']
    list_filter = ['is_resolved']


@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = ['order', 'tracking_number', 'carrier', 'status', 'estimated_delivery']
    list_filter = ['status', 'carrier']
