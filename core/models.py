import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    """Extended User model for the Smart Glove system."""
    HAND_CHOICES = [
        ('left', 'Left'),
        ('right', 'Right'),
        ('both', 'Both'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    phone = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    hand_preference = models.CharField(max_length=5, choices=HAND_CHOICES, default='right')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_full_name() or self.username}"

    @property
    def total_orders(self):
        return self.orders.count()

    @property
    def active_orders(self):
        return self.orders.exclude(status__in=['delivered', 'cancelled']).count()


class MedicalProfile(models.Model):
    """Medical details linked to a User."""
    BLOOD_GROUPS = [
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='medical_profile')
    conditions = models.JSONField(default=list, blank=True, help_text="List of medical conditions")
    allergies = models.TextField(blank=True)
    blood_group = models.CharField(max_length=5, choices=BLOOD_GROUPS, blank=True)
    emergency_contact_name = models.CharField(max_length=150, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)
    emergency_contact_relation = models.CharField(max_length=50, blank=True)
    disability_type = models.CharField(max_length=200, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Medical Profile: {self.user}"


class HandScan(models.Model):
    """8-angle hand scan images from the mobile app."""
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('rescan_requested', 'Rescan Requested'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='hand_scans')
    image = models.ImageField(upload_to='hand_scans/%Y/%m/')
    angle_index = models.IntegerField(help_text="Scan angle index (1-8)")
    scan_session_id = models.UUIDField(default=uuid.uuid4, help_text="Groups 8 scans from one session")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_notes = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='reviewed_scans'
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ['scan_session_id', 'angle_index']

    def __str__(self):
        return f"Scan {self.angle_index}/8 - {self.user} ({self.status})"


class Measurement(models.Model):
    """Hand measurement data from MediaPipe/ARCore/ARKit."""
    SOURCE_CHOICES = [
        ('mediapipe', 'MediaPipe Hands'),
        ('arcore', 'ARCore Depth'),
        ('arkit', 'ARKit Depth'),
        ('fusion', 'Multi-view Fusion'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='measurements')
    scan_session_id = models.UUIDField(help_text="Links to HandScan session")
    finger_lengths = models.JSONField(default=dict, help_text="Finger length measurements in mm")
    palm_width = models.FloatField(null=True, blank=True, help_text="Palm width in mm")
    palm_length = models.FloatField(null=True, blank=True, help_text="Palm length in mm")
    wrist_circumference = models.FloatField(null=True, blank=True, help_text="Wrist circumference in mm")
    hand_circumference = models.FloatField(null=True, blank=True, help_text="Hand circumference in mm")
    depth_data = models.JSONField(default=dict, blank=True, help_text="Raw depth map data")
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='mediapipe')
    confidence_score = models.FloatField(default=0.0, help_text="AI confidence 0-1")
    is_calibrated = models.BooleanField(default=False)
    calibration_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Measurement - {self.user} ({self.source}, {self.confidence_score:.0%})"


class Order(models.Model):
    """Glove orders linked to users and measurements."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('processing', 'Processing'),
        ('manufacturing', 'Manufacturing'),
        ('quality_check', 'Quality Check'),
        ('ready', 'Ready to Ship'),
        ('shipped', 'Shipped'),
        ('in_transit', 'In Transit'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    measurement = models.ForeignKey(
        Measurement, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders'
    )
    order_number = models.CharField(max_length=20, unique=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    hand = models.CharField(max_length=5, choices=User.HAND_CHOICES, default='right')
    admin_notes = models.TextField(blank=True)
    priority = models.IntegerField(default=0, help_text="Higher = more urgent")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.order_number:
            import random
            # Generate order number like GVL-20240101-XXXX with random suffix
            today = timezone.now().strftime('%Y%m%d')
            while True:
                suffix = random.randint(1000, 9999)
                candidate = f"GVL-{today}-{suffix}"
                if not Order.objects.filter(order_number=candidate).exists():
                    self.order_number = candidate
                    break
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.order_number} - {self.user} ({self.status})"


class GestureProfile(models.Model):
    """Gesture-to-action mappings for the smart glove."""
    GESTURE_TYPES = [
        ('fist', 'Fist'),
        ('palm', 'Open Palm'),
        ('pinch', 'Pinch'),
        ('point', 'Point'),
        ('thumbs_up', 'Thumbs Up'),
        ('thumbs_down', 'Thumbs Down'),
        ('wave', 'Wave'),
        ('grab', 'Grab'),
        ('release', 'Release'),
        ('custom', 'Custom'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='gesture_profiles')
    gesture_name = models.CharField(max_length=100)
    gesture_type = models.CharField(max_length=20, choices=GESTURE_TYPES)
    mapped_action = models.CharField(max_length=200, help_text="Action mapped to this gesture")
    action_category = models.CharField(max_length=100, blank=True, help_text="e.g., Home Automation, Communication")
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['gesture_name']

    def __str__(self):
        return f"{self.gesture_name} → {self.mapped_action}"


class Feedback(models.Model):
    """User feedback, complaints, and suggestions."""
    CATEGORY_CHOICES = [
        ('complaint', 'Complaint'),
        ('suggestion', 'Suggestion'),
        ('bug', 'Bug Report'),
        ('praise', 'Praise'),
        ('other', 'Other'),
    ]
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='feedbacks')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    admin_response = models.TextField(blank=True)
    responded_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='responded_feedbacks'
    )
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Feedback'

    def __str__(self):
        return f"[{self.category}] {self.subject}"


class SOSAlert(models.Model):
    """Emergency SOS alerts from users."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sos_alerts')
    message = models.TextField(blank=True)
    location_lat = models.FloatField(null=True, blank=True)
    location_lng = models.FloatField(null=True, blank=True)
    location_address = models.TextField(blank=True)
    is_resolved = models.BooleanField(default=False)
    resolved_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='resolved_sos'
    )
    resolution_notes = models.TextField(blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'SOS Alert'
        verbose_name_plural = 'SOS Alerts'

    def __str__(self):
        status = "Resolved" if self.is_resolved else "ACTIVE"
        return f"SOS [{status}] - {self.user}"


class Shipment(models.Model):
    """Shipping/tracking information for orders."""
    STATUS_CHOICES = [
        ('preparing', 'Preparing'),
        ('shipped', 'Shipped'),
        ('in_transit', 'In Transit'),
        ('out_for_delivery', 'Out for Delivery'),
        ('delivered', 'Delivered'),
        ('returned', 'Returned'),
    ]
    CARRIER_CHOICES = [
        ('delhivery', 'Delhivery'),
        ('bluedart', 'BlueDart'),
        ('dtdc', 'DTDC'),
        ('fedex', 'FedEx'),
        ('dhl', 'DHL'),
        ('india_post', 'India Post'),
        ('other', 'Other'),
    ]

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='shipment')
    tracking_number = models.CharField(max_length=100, blank=True)
    carrier = models.CharField(max_length=20, choices=CARRIER_CHOICES, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='preparing')
    estimated_delivery = models.DateField(null=True, blank=True)
    shipped_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Shipment {self.tracking_number or 'N/A'} - {self.order.order_number}"
