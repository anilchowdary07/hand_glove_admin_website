from rest_framework import viewsets, status, permissions
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.response import Response
from django.contrib.auth import authenticate
from core.models import (
    User, MedicalProfile, HandScan, Measurement,
    Order, GestureProfile, Feedback, SOSAlert, Shipment
)
from core.serializers import (
    UserSerializer, UserRegistrationSerializer, MedicalProfileSerializer,
    HandScanSerializer, MeasurementSerializer, OrderSerializer,
    GestureProfileSerializer, FeedbackSerializer, SOSAlertSerializer,
    ShipmentSerializer
)


class IsAdminOrOwner(permissions.BasePermission):
    """Allow admin full access, users can only see their own data."""
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        if hasattr(obj, 'user'):
            return obj.user == request.user
        return obj == request.user


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def api_login(request):
    username = request.data.get('username')
    password = request.data.get('password')
    user = authenticate(username=username, password=password)
    if user:
        return Response({
            'id': str(user.id),
            'username': user.username,
            'email': user.email,
            'name': user.get_full_name(),
        })
    return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def api_register(request):
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.filter(is_staff=False)
    serializer_class = UserSerializer
    permission_classes = [IsAdminOrOwner]
    search_fields = ['first_name', 'last_name', 'email', 'username']
    filterset_fields = ['hand_preference', 'is_active']


class MedicalProfileViewSet(viewsets.ModelViewSet):
    serializer_class = MedicalProfileSerializer
    permission_classes = [IsAdminOrOwner]

    def get_queryset(self):
        return MedicalProfile.objects.filter(user_id=self.kwargs.get('user_pk'))

    def perform_create(self, serializer):
        serializer.save(user_id=self.kwargs.get('user_pk'))


class HandScanViewSet(viewsets.ModelViewSet):
    queryset = HandScan.objects.all()
    serializer_class = HandScanSerializer
    permission_classes = [IsAdminOrOwner]
    filterset_fields = ['status', 'user', 'scan_session_id']


class MeasurementViewSet(viewsets.ModelViewSet):
    queryset = Measurement.objects.all()
    serializer_class = MeasurementSerializer
    permission_classes = [IsAdminOrOwner]
    filterset_fields = ['source', 'user', 'is_calibrated']


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAdminOrOwner]
    filterset_fields = ['status', 'user', 'hand']
    search_fields = ['order_number']


class GestureProfileViewSet(viewsets.ModelViewSet):
    queryset = GestureProfile.objects.all()
    serializer_class = GestureProfileSerializer
    permission_classes = [IsAdminOrOwner]
    filterset_fields = ['user', 'gesture_type', 'is_active']


class FeedbackViewSet(viewsets.ModelViewSet):
    queryset = Feedback.objects.all()
    serializer_class = FeedbackSerializer
    permission_classes = [IsAdminOrOwner]
    filterset_fields = ['status', 'category', 'user']


class SOSAlertViewSet(viewsets.ModelViewSet):
    queryset = SOSAlert.objects.all()
    serializer_class = SOSAlertSerializer
    permission_classes = [IsAdminOrOwner]
    filterset_fields = ['is_resolved', 'user']


class ShipmentViewSet(viewsets.ModelViewSet):
    queryset = Shipment.objects.all()
    serializer_class = ShipmentSerializer
    filterset_fields = ['status', 'carrier']
