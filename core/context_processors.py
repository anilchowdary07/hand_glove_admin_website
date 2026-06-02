from core.models import SOSAlert


def sidebar_context(request):
    """Add sidebar data to all templates."""
    context = {
        'sidebar_items': [
            {'name': 'Dashboard', 'url': '/', 'icon': 'dashboard', 'id': 'dashboard'},
            {'name': 'Users', 'url': '/users/', 'icon': 'people', 'id': 'users'},
            {'name': 'Orders', 'url': '/orders/', 'icon': 'shopping_cart', 'id': 'orders'},
            {'name': 'Hand Scans', 'url': '/scans/', 'icon': 'pan_tool', 'id': 'scans'},
            {'name': 'Manufacturing', 'url': '/manufacturing/', 'icon': 'precision_manufacturing', 'id': 'manufacturing'},
            {'name': 'Shipping', 'url': '/shipping/', 'icon': 'local_shipping', 'id': 'shipping'},
            {'name': 'Gestures', 'url': '/gestures/', 'icon': 'gesture', 'id': 'gestures'},
            {'name': 'Feedback', 'url': '/feedback/', 'icon': 'feedback', 'id': 'feedback'},
            {'name': 'SOS Alerts', 'url': '/sos/', 'icon': 'emergency', 'id': 'sos'},
            {'name': 'Settings', 'url': '/settings/', 'icon': 'settings', 'id': 'settings'},
        ],
    }

    # Add unresolved SOS count for badge
    if request.user.is_authenticated:
        context['sos_unresolved_count'] = SOSAlert.objects.filter(is_resolved=False).count()

    return context
