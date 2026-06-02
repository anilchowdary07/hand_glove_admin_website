from django.urls import path, include
from rest_framework.routers import DefaultRouter
from core import api_views

router = DefaultRouter()
router.register(r'users', api_views.UserViewSet)
router.register(r'scans', api_views.HandScanViewSet)
router.register(r'measurements', api_views.MeasurementViewSet)
router.register(r'orders', api_views.OrderViewSet)
router.register(r'gestures', api_views.GestureProfileViewSet)
router.register(r'feedback', api_views.FeedbackViewSet)
router.register(r'sos', api_views.SOSAlertViewSet)
router.register(r'shipments', api_views.ShipmentViewSet)

urlpatterns = [
    path('auth/login/', api_views.api_login, name='api_login'),
    path('auth/register/', api_views.api_register, name='api_register'),
    path('', include(router.urls)),
]
