from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from django.http import JsonResponse
from datetime import timedelta
import json

from core.models import (
    User, MedicalProfile, HandScan, Measurement,
    Order, GestureProfile, Feedback, SOSAlert, Shipment
)
from core.forms import (
    LoginForm, OrderStatusForm, ScanReviewForm,
    GestureForm, FeedbackResponseForm, ShipmentForm, AdminProfileForm
)


# ─── Authentication ─────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = LoginForm()
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password']
            )
            if user is not None and user.is_staff:
                login(request, user)
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid credentials or insufficient permissions.')

    return render(request, 'auth/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


# ─── Dashboard ──────────────────────────────────────────────────

@login_required
def dashboard(request):
    now = timezone.now()
    thirty_days_ago = now - timedelta(days=30)

    # KPI data
    total_users = User.objects.filter(is_staff=False).count()
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status='pending').count()
    manufacturing_orders = Order.objects.filter(status='manufacturing').count()
    shipped_orders = Order.objects.filter(status__in=['shipped', 'in_transit']).count()
    sos_active = SOSAlert.objects.filter(is_resolved=False).count()

    # Chart data — orders per day (last 30 days)
    orders_by_day = []
    for i in range(30):
        day = (now - timedelta(days=29 - i)).date()
        count = Order.objects.filter(created_at__date=day).count()
        orders_by_day.append({'date': day.strftime('%b %d'), 'count': count})

    # Order status distribution
    status_dist = Order.objects.values('status').annotate(count=Count('id'))
    status_labels = [s['status'].replace('_', ' ').title() for s in status_dist]
    status_values = [s['count'] for s in status_dist]

    # Recent activity — last 10 orders
    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:10]

    # Recent SOS
    recent_sos = SOSAlert.objects.filter(is_resolved=False).select_related('user')[:5]

    # Recent feedback
    recent_feedback = Feedback.objects.filter(status='open').select_related('user')[:5]

    # Pending scans
    pending_scans = HandScan.objects.filter(status='pending').count()

    context = {
        'page_title': 'Dashboard',
        'active_page': 'dashboard',
        'total_users': total_users,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'manufacturing_orders': manufacturing_orders,
        'shipped_orders': shipped_orders,
        'sos_active': sos_active,
        'pending_scans': pending_scans,
        'orders_by_day': json.dumps(orders_by_day),
        'status_labels': json.dumps(status_labels),
        'status_values': json.dumps(status_values),
        'recent_orders': recent_orders,
        'recent_sos': recent_sos,
        'recent_feedback': recent_feedback,
    }
    return render(request, 'dashboard/index.html', context)


# ─── Users ──────────────────────────────────────────────────────

@login_required
def user_list(request):
    search = request.GET.get('search', '')
    hand = request.GET.get('hand', '')
    status = request.GET.get('status', '')

    users = User.objects.filter(is_staff=False).select_related('medical_profile')

    if search:
        users = users.filter(
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(email__icontains=search) |
            Q(username__icontains=search) |
            Q(phone__icontains=search)
        )
    if hand:
        users = users.filter(hand_preference=hand)
    if status == 'active':
        users = users.filter(is_active=True)
    elif status == 'inactive':
        users = users.filter(is_active=False)

    users = users.annotate(order_count=Count('orders'))

    context = {
        'page_title': 'Users',
        'active_page': 'users',
        'users': users,
        'search': search,
        'hand_filter': hand,
        'status_filter': status,
        'total_count': users.count(),
    }
    return render(request, 'users/list.html', context)


@login_required
def user_detail(request, user_id):
    user = get_object_or_404(User, id=user_id)
    medical = MedicalProfile.objects.filter(user=user).first()
    scans = HandScan.objects.filter(user=user).order_by('scan_session_id', 'angle_index')
    measurements = Measurement.objects.filter(user=user)
    orders = Order.objects.filter(user=user)
    gestures = GestureProfile.objects.filter(user=user)
    feedbacks = Feedback.objects.filter(user=user)

    context = {
        'page_title': f'User: {user.get_full_name() or user.username}',
        'active_page': 'users',
        'profile_user': user,
        'medical': medical,
        'scans': scans,
        'measurements': measurements,
        'orders': orders,
        'gestures': gestures,
        'feedbacks': feedbacks,
    }
    return render(request, 'users/detail.html', context)


# ─── Orders ─────────────────────────────────────────────────────

@login_required
def order_list(request):
    status_filter = request.GET.get('status', '')
    search = request.GET.get('search', '')

    orders = Order.objects.select_related('user', 'measurement')

    if status_filter:
        orders = orders.filter(status=status_filter)
    if search:
        orders = orders.filter(
            Q(order_number__icontains=search) |
            Q(user__first_name__icontains=search) |
            Q(user__last_name__icontains=search) |
            Q(user__email__icontains=search)
        )

    status_choices = Order.STATUS_CHOICES

    context = {
        'page_title': 'Orders',
        'active_page': 'orders',
        'orders': orders,
        'status_choices': status_choices,
        'status_filter': status_filter,
        'search': search,
        'total_count': orders.count(),
    }
    return render(request, 'orders/list.html', context)


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order.objects.select_related('user', 'measurement'), id=order_id)
    user = order.user
    medical = MedicalProfile.objects.filter(user=user).first()
    scans = HandScan.objects.filter(user=user).order_by('angle_index')
    shipment = Shipment.objects.filter(order=order).first()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'update_status':
            form = OrderStatusForm(request.POST)
            if form.is_valid():
                order.status = form.cleaned_data['status']
                if form.cleaned_data.get('admin_notes'):
                    order.admin_notes = form.cleaned_data['admin_notes']
                order.save()
                messages.success(request, f'Order status updated to {order.get_status_display()}')
                return redirect('order_detail', order_id=order_id)

        elif action == 'update_shipment':
            if shipment:
                ship_form = ShipmentForm(request.POST, instance=shipment)
            else:
                ship_form = ShipmentForm(request.POST)
            if ship_form.is_valid():
                ship = ship_form.save(commit=False)
                ship.order = order
                if ship.status == 'shipped' and not ship.shipped_at:
                    ship.shipped_at = timezone.now()
                elif ship.status == 'delivered' and not ship.delivered_at:
                    ship.delivered_at = timezone.now()
                    order.status = 'delivered'
                    order.save()
                ship.save()
                messages.success(request, 'Shipment updated successfully')
                return redirect('order_detail', order_id=order_id)

    status_form = OrderStatusForm(initial={'status': order.status, 'admin_notes': order.admin_notes})
    ship_form = ShipmentForm(instance=shipment) if shipment else ShipmentForm()

    context = {
        'page_title': f'Order {order.order_number}',
        'active_page': 'orders',
        'order': order,
        'profile_user': user,
        'medical': medical,
        'scans': scans,
        'shipment': shipment,
        'status_form': status_form,
        'ship_form': ship_form,
    }
    return render(request, 'orders/detail.html', context)


# ─── Hand Scans ─────────────────────────────────────────────────

@login_required
def scan_list(request):
    status_filter = request.GET.get('status', 'pending')
    scans = HandScan.objects.select_related('user')

    if status_filter:
        scans = scans.filter(status=status_filter)

    context = {
        'page_title': 'Hand Scan Review',
        'active_page': 'scans',
        'scans': scans,
        'status_filter': status_filter,
        'status_choices': HandScan.STATUS_CHOICES,
        'total_count': scans.count(),
    }
    return render(request, 'scans/list.html', context)


@login_required
def scan_review(request, scan_id):
    scan = get_object_or_404(HandScan.objects.select_related('user'), id=scan_id)

    # Get all scans from same session
    session_scans = HandScan.objects.filter(
        scan_session_id=scan.scan_session_id
    ).order_by('angle_index')

    if request.method == 'POST':
        form = ScanReviewForm(request.POST)
        if form.is_valid():
            scan.status = form.cleaned_data['status']
            scan.admin_notes = form.cleaned_data.get('admin_notes', '')
            scan.reviewed_by = request.user
            scan.reviewed_at = timezone.now()
            scan.save()
            messages.success(request, f'Scan {scan.get_status_display()}')
            return redirect('scan_list')
    else:
        form = ScanReviewForm()

    context = {
        'page_title': 'Scan Review',
        'active_page': 'scans',
        'scan': scan,
        'session_scans': session_scans,
        'form': form,
    }
    return render(request, 'scans/review.html', context)


# ─── Manufacturing ──────────────────────────────────────────────

@login_required
def manufacturing(request):
    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        new_status = request.POST.get('status')
        order = get_object_or_404(Order, id=order_id)
        order.status = new_status
        order.save()
        messages.success(request, f'Order {order.order_number} moved to {order.get_status_display()}')
        return redirect('manufacturing')

    pipeline = {
        'confirmed': Order.objects.filter(status='confirmed').select_related('user'),
        'processing': Order.objects.filter(status='processing').select_related('user'),
        'manufacturing': Order.objects.filter(status='manufacturing').select_related('user'),
        'quality_check': Order.objects.filter(status='quality_check').select_related('user'),
        'ready': Order.objects.filter(status='ready').select_related('user'),
    }

    context = {
        'page_title': 'Manufacturing Pipeline',
        'active_page': 'manufacturing',
        'pipeline': pipeline,
    }
    return render(request, 'manufacturing/pipeline.html', context)


# ─── Shipping ───────────────────────────────────────────────────

@login_required
def shipping_list(request):
    status_filter = request.GET.get('status', '')
    shipments = Shipment.objects.select_related('order', 'order__user')

    if status_filter:
        shipments = shipments.filter(status=status_filter)

    if request.method == 'POST':
        shipment_id = request.POST.get('shipment_id')
        shipment = get_object_or_404(Shipment, id=shipment_id)
        form = ShipmentForm(request.POST, instance=shipment)
        if form.is_valid():
            ship = form.save(commit=False)
            if ship.status == 'shipped' and not ship.shipped_at:
                ship.shipped_at = timezone.now()
            elif ship.status == 'delivered' and not ship.delivered_at:
                ship.delivered_at = timezone.now()
                ship.order.status = 'delivered'
                ship.order.save()
            ship.save()
            messages.success(request, 'Shipment updated')
            return redirect('shipping_list')

    context = {
        'page_title': 'Shipping',
        'active_page': 'shipping',
        'shipments': shipments,
        'status_choices': Shipment.STATUS_CHOICES,
        'status_filter': status_filter,
    }
    return render(request, 'shipping/list.html', context)


# ─── Gestures ───────────────────────────────────────────────────

@login_required
def gesture_list(request):
    search = request.GET.get('search', '')
    gestures = GestureProfile.objects.select_related('user')

    if search:
        gestures = gestures.filter(
            Q(gesture_name__icontains=search) |
            Q(mapped_action__icontains=search) |
            Q(user__first_name__icontains=search)
        )

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'toggle':
            gesture_id = request.POST.get('gesture_id')
            gesture = get_object_or_404(GestureProfile, id=gesture_id)
            gesture.is_active = not gesture.is_active
            gesture.save()
            messages.success(request, f'Gesture {"activated" if gesture.is_active else "deactivated"}')
            return redirect('gesture_list')

    context = {
        'page_title': 'Gesture Management',
        'active_page': 'gestures',
        'gestures': gestures,
        'search': search,
        'gesture_types': GestureProfile.GESTURE_TYPES,
    }
    return render(request, 'gestures/list.html', context)


# ─── Feedback ───────────────────────────────────────────────────

@login_required
def feedback_list(request):
    status_filter = request.GET.get('status', '')
    category_filter = request.GET.get('category', '')
    feedbacks = Feedback.objects.select_related('user')

    if status_filter:
        feedbacks = feedbacks.filter(status=status_filter)
    if category_filter:
        feedbacks = feedbacks.filter(category=category_filter)

    if request.method == 'POST':
        feedback_id = request.POST.get('feedback_id')
        feedback = get_object_or_404(Feedback, id=feedback_id)
        form = FeedbackResponseForm(request.POST)
        if form.is_valid():
            feedback.admin_response = form.cleaned_data['admin_response']
            feedback.status = form.cleaned_data['status']
            feedback.responded_by = request.user
            if form.cleaned_data['status'] == 'resolved':
                feedback.resolved_at = timezone.now()
            feedback.save()
            messages.success(request, 'Feedback response saved')
            return redirect('feedback_list')

    context = {
        'page_title': 'Feedback',
        'active_page': 'feedback',
        'feedbacks': feedbacks,
        'status_choices': Feedback.STATUS_CHOICES,
        'category_choices': Feedback.CATEGORY_CHOICES,
        'status_filter': status_filter,
        'category_filter': category_filter,
    }
    return render(request, 'feedback/list.html', context)


# ─── SOS Alerts ─────────────────────────────────────────────────

@login_required
def sos_list(request):
    filter_type = request.GET.get('filter', 'active')
    alerts = SOSAlert.objects.select_related('user')

    if filter_type == 'active':
        alerts = alerts.filter(is_resolved=False)
    elif filter_type == 'resolved':
        alerts = alerts.filter(is_resolved=True)

    if request.method == 'POST':
        alert_id = request.POST.get('alert_id')
        alert = get_object_or_404(SOSAlert, id=alert_id)
        alert.is_resolved = True
        alert.resolved_by = request.user
        alert.resolution_notes = request.POST.get('resolution_notes', '')
        alert.resolved_at = timezone.now()
        alert.save()
        messages.success(request, 'SOS Alert resolved')
        return redirect('sos_list')

    context = {
        'page_title': 'SOS Alerts',
        'active_page': 'sos',
        'alerts': alerts,
        'filter_type': filter_type,
        'active_count': SOSAlert.objects.filter(is_resolved=False).count(),
    }
    return render(request, 'sos/list.html', context)


# ─── Settings ───────────────────────────────────────────────────

@login_required
def settings_view(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'update_profile':
            form = AdminProfileForm(request.POST, instance=request.user)
            if form.is_valid():
                form.save()
                messages.success(request, 'Profile updated successfully')
                return redirect('settings')
        elif action == 'change_password':
            current = request.POST.get('current_password')
            new_pw = request.POST.get('new_password')
            confirm_pw = request.POST.get('confirm_password')
            if not request.user.check_password(current):
                messages.error(request, 'Current password is incorrect')
            elif new_pw != confirm_pw:
                messages.error(request, 'New passwords do not match')
            elif len(new_pw) < 8:
                messages.error(request, 'Password must be at least 8 characters')
            else:
                request.user.set_password(new_pw)
                request.user.save()
                login(request, request.user)
                messages.success(request, 'Password changed successfully')
                return redirect('settings')

    form = AdminProfileForm(instance=request.user)

    context = {
        'page_title': 'Settings',
        'active_page': 'settings',
        'form': form,
    }
    return render(request, 'settings/index.html', context)
