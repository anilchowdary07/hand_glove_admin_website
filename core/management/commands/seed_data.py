import uuid
import random
from datetime import timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import (
    User, MedicalProfile, HandScan, Measurement,
    Order, GestureProfile, Feedback, SOSAlert, Shipment
)


class Command(BaseCommand):
    help = 'Seed database with realistic demo data'

    def handle(self, *args, **options):
        self.stdout.write('🌱 Seeding database...\n')

        # Create admin superuser if not exists
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@gloveadmin.com',
                password='admin123',
                first_name='Admin',
                last_name='User',
            )
            self.stdout.write(self.style.SUCCESS('✅ Admin user created (admin / admin123)'))

        # Sample data
        first_names = ['Arun', 'Priya', 'Rahul', 'Sneha', 'Vikram', 'Anita', 'Deepak', 'Kavya',
                       'Suresh', 'Meera', 'Ravi', 'Lakshmi', 'Arjun', 'Divya', 'Karthik',
                       'Pooja', 'Sanjay', 'Nandini', 'Harish', 'Swathi']
        last_names = ['Sharma', 'Patel', 'Kumar', 'Singh', 'Reddy', 'Nair', 'Gupta', 'Joshi',
                      'Iyer', 'Rao', 'Verma', 'Mehta', 'Das', 'Pillai', 'Menon',
                      'Choudhury', 'Bhat', 'Agarwal', 'Mishra', 'Tiwari']
        conditions_pool = [
            'Cerebral Palsy', 'Stroke Recovery', 'Spinal Cord Injury',
            'Parkinson\'s Disease', 'Multiple Sclerosis', 'Arthritis',
            'Carpal Tunnel Syndrome', 'Peripheral Neuropathy',
            'Muscular Dystrophy', 'Traumatic Brain Injury',
        ]
        cities = ['Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Hyderabad', 'Pune', 'Kolkata',
                  'Ahmedabad', 'Jaipur', 'Lucknow']
        states = ['Maharashtra', 'Delhi', 'Karnataka', 'Tamil Nadu', 'Telangana', 'Maharashtra',
                  'West Bengal', 'Gujarat', 'Rajasthan', 'Uttar Pradesh']

        gesture_mappings = [
            ('Fist Clench', 'fist', 'Light ON', 'Home Automation'),
            ('Open Palm', 'palm', 'Fan ON', 'Home Automation'),
            ('Pinch Gesture', 'pinch', 'Volume Up', 'Media Control'),
            ('Point Forward', 'point', 'Play Music', 'Media Control'),
            ('Thumbs Up', 'thumbs_up', 'Send OK Message', 'Communication'),
            ('Wave Right', 'wave', 'Call Emergency', 'Communication'),
            ('Grab Motion', 'grab', 'Lock Door', 'Home Automation'),
            ('Release', 'release', 'Unlock Door', 'Home Automation'),
            ('Thumbs Down', 'thumbs_down', 'Send Help Message', 'Communication'),
            ('Custom Swipe', 'custom', 'Toggle AC', 'Home Automation'),
        ]

        feedback_subjects = [
            ('Glove fitting is too tight', 'complaint'),
            ('Battery life could be improved', 'suggestion'),
            ('App crashes during scan', 'bug'),
            ('Amazing product, changed my life!', 'praise'),
            ('Gesture recognition is slow', 'complaint'),
            ('Add more gesture options', 'suggestion'),
            ('Bluetooth disconnects frequently', 'bug'),
            ('Customer support was excellent', 'praise'),
            ('Charging port is fragile', 'complaint'),
            ('Please add voice control', 'suggestion'),
        ]

        now = timezone.now()
        users_created = []

        # Create 20 users with medical profiles
        for i in range(20):
            username = f"{first_names[i].lower()}.{last_names[i].lower()}"
            if User.objects.filter(username=username).exists():
                users_created.append(User.objects.get(username=username))
                continue

            user = User.objects.create_user(
                username=username,
                email=f"{username}@example.com",
                password='user123456',
                first_name=first_names[i],
                last_name=last_names[i],
                phone=f"+91 {random.randint(70000, 99999)} {random.randint(10000, 99999)}",
                date_of_birth=timezone.datetime(
                    random.randint(1960, 2005), random.randint(1, 12), random.randint(1, 28)
                ).date(),
                hand_preference=random.choice(['left', 'right', 'both']),
                city=cities[i % len(cities)],
                state=states[i % len(states)],
                country='India',
                pincode=str(random.randint(100000, 999999)),
                is_active=random.random() > 0.1,
            )
            user.created_at = now - timedelta(days=random.randint(1, 180))
            user.save(update_fields=['created_at'])

            # Medical profile
            num_conditions = random.randint(1, 3)
            MedicalProfile.objects.create(
                user=user,
                conditions=random.sample(conditions_pool, num_conditions),
                allergies=random.choice(['None', 'Latex', 'Adhesive tape', 'Nickel', '']),
                blood_group=random.choice(['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']),
                emergency_contact_name=f"{random.choice(first_names)} {random.choice(last_names)}",
                emergency_contact_phone=f"+91 {random.randint(70000, 99999)} {random.randint(10000, 99999)}",
                emergency_contact_relation=random.choice(['Spouse', 'Parent', 'Sibling', 'Child', 'Friend']),
                disability_type=random.choice(conditions_pool),
                notes=random.choice(['', 'Requires extra care', 'Sensitive skin', 'Left hand dominant']),
            )

            users_created.append(user)

        self.stdout.write(self.style.SUCCESS(f'✅ {len(users_created)} users created'))

        # Create hand scans (8 per session, 1-2 sessions per user)
        scan_count = 0
        for user in users_created[:15]:
            num_sessions = random.randint(1, 2)
            for _ in range(num_sessions):
                session_id = uuid.uuid4()
                for angle in range(1, 9):
                    HandScan.objects.create(
                        user=user,
                        image='hand_scans/sample_scan.jpg',  # placeholder path
                        angle_index=angle,
                        scan_session_id=session_id,
                        status=random.choice(['pending', 'approved', 'approved', 'approved']),
                    )
                    scan_count += 1

        self.stdout.write(self.style.SUCCESS(f'✅ {scan_count} hand scans created'))

        # Create measurements
        measurement_count = 0
        for user in users_created[:15]:
            Measurement.objects.create(
                user=user,
                scan_session_id=uuid.uuid4(),
                finger_lengths={
                    'thumb': round(random.uniform(50, 70), 1),
                    'index': round(random.uniform(65, 85), 1),
                    'middle': round(random.uniform(70, 90), 1),
                    'ring': round(random.uniform(65, 85), 1),
                    'pinky': round(random.uniform(50, 70), 1),
                },
                palm_width=round(random.uniform(75, 95), 1),
                palm_length=round(random.uniform(95, 115), 1),
                wrist_circumference=round(random.uniform(140, 180), 1),
                hand_circumference=round(random.uniform(190, 230), 1),
                source=random.choice(['mediapipe', 'arcore', 'arkit', 'fusion']),
                confidence_score=round(random.uniform(0.75, 0.99), 2),
                is_calibrated=random.random() > 0.3,
            )
            measurement_count += 1

        self.stdout.write(self.style.SUCCESS(f'✅ {measurement_count} measurements created'))

        # Create orders
        order_statuses = ['pending', 'confirmed', 'processing', 'manufacturing',
                          'quality_check', 'ready', 'shipped', 'in_transit', 'delivered', 'cancelled']
        order_count = 0
        for user in users_created[:18]:
            num_orders = random.randint(1, 2)
            for _ in range(num_orders):
                measurement = Measurement.objects.filter(user=user).first()
                order = Order.objects.create(
                    user=user,
                    measurement=measurement,
                    status=random.choice(order_statuses),
                    hand=user.hand_preference,
                    total_amount=Decimal(str(random.randint(15000, 45000))),
                    priority=random.randint(0, 3),
                )
                order.created_at = now - timedelta(days=random.randint(1, 90))
                order.save(update_fields=['created_at'])

                # Create shipment for shipped/delivered orders
                if order.status in ['shipped', 'in_transit', 'delivered']:
                    carriers = ['delhivery', 'bluedart', 'dtdc', 'fedex']
                    ship_status_map = {
                        'shipped': 'shipped',
                        'in_transit': 'in_transit',
                        'delivered': 'delivered',
                    }
                    Shipment.objects.create(
                        order=order,
                        tracking_number=f"TRK{random.randint(100000000, 999999999)}",
                        carrier=random.choice(carriers),
                        status=ship_status_map[order.status],
                        estimated_delivery=(now + timedelta(days=random.randint(1, 14))).date(),
                        shipped_at=now - timedelta(days=random.randint(1, 10)),
                        delivered_at=now - timedelta(days=random.randint(0, 5)) if order.status == 'delivered' else None,
                    )

                order_count += 1

        self.stdout.write(self.style.SUCCESS(f'✅ {order_count} orders created'))

        # Create gesture profiles
        gesture_count = 0
        for user in users_created[:12]:
            num_gestures = random.randint(3, 7)
            selected_gestures = random.sample(gesture_mappings, min(num_gestures, len(gesture_mappings)))
            for name, gtype, action, category in selected_gestures:
                GestureProfile.objects.create(
                    user=user,
                    gesture_name=name,
                    gesture_type=gtype,
                    mapped_action=action,
                    action_category=category,
                    is_active=random.random() > 0.2,
                )
                gesture_count += 1

        self.stdout.write(self.style.SUCCESS(f'✅ {gesture_count} gesture profiles created'))

        # Create feedback
        feedback_count = 0
        for user in random.sample(users_created, min(10, len(users_created))):
            subject, category = random.choice(feedback_subjects)
            Feedback.objects.create(
                user=user,
                category=category,
                subject=subject,
                message=f"Detailed description about: {subject}. This is important feedback from a real user.",
                status=random.choice(['open', 'open', 'in_progress', 'resolved']),
            )
            feedback_count += 1

        self.stdout.write(self.style.SUCCESS(f'✅ {feedback_count} feedback items created'))

        # Create SOS alerts
        sos_count = 0
        for user in random.sample(users_created, min(6, len(users_created))):
            SOSAlert.objects.create(
                user=user,
                message=random.choice([
                    'Emergency! I fell and cannot get up.',
                    'Experiencing severe hand pain.',
                    'Glove malfunction during outdoor activity.',
                    'Need immediate medical assistance.',
                    'Lost GPS signal, need help.',
                    'Battery critical during outdoor use.',
                ]),
                location_lat=round(random.uniform(8.0, 35.0), 6),
                location_lng=round(random.uniform(68.0, 97.0), 6),
                location_address=f"{random.choice(cities)}, {random.choice(states)}, India",
                is_resolved=random.random() > 0.5,
            )
            sos_count += 1

        self.stdout.write(self.style.SUCCESS(f'✅ {sos_count} SOS alerts created'))
        self.stdout.write(self.style.SUCCESS('\n🎉 Seeding complete!'))
        self.stdout.write(self.style.WARNING('Admin login: admin / admin123'))
