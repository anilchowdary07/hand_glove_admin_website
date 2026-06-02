from django.urls import path
from core import views

urlpatterns = [
    # Auth
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Users
    path('users/', views.user_list, name='user_list'),
    path('users/<uuid:user_id>/', views.user_detail, name='user_detail'),

    # Orders
    path('orders/', views.order_list, name='order_list'),
    path('orders/<uuid:order_id>/', views.order_detail, name='order_detail'),

    # Hand Scans
    path('scans/', views.scan_list, name='scan_list'),
    path('scans/<int:scan_id>/review/', views.scan_review, name='scan_review'),

    # Manufacturing
    path('manufacturing/', views.manufacturing, name='manufacturing'),

    # Shipping
    path('shipping/', views.shipping_list, name='shipping_list'),

    # Gestures
    path('gestures/', views.gesture_list, name='gesture_list'),

    # Feedback
    path('feedback/', views.feedback_list, name='feedback_list'),

    # SOS Alerts
    path('sos/', views.sos_list, name='sos_list'),

    # Settings
    path('settings/', views.settings_view, name='settings'),
]
