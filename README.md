# GloveAdmin — Assistive Smart Glove Portal

An ultra-premium, high-vibrancy, medical-grade web administration and telemetry portal for the **Assistive Smart Glove** system. Built with Django, Django REST Framework (DRF), and custom Tailwind CSS, this portal is designed to manage users, orders, customized hand-scans, device calibration profiles, gestures, and active SOS/Support requests in real time.

---

## 🎨 Visual Philosophy (Premium SaaS)

- **Luxury Dark Mesh Navigation:** Styled with a premium midnight backdrop (`#090d16` to `#060910`) and vibrant neon action indicators.
- **Glassmorphism Metrics:** Floating KPI dashboard elements with adaptive ambient shadows (`shadow-glow-brand`, `shadow-glow-red`, `shadow-glow-emerald`).
- **SaaS Inline Status Tabs:** Compact status decks and inline filters for handling hundreds of customers and orders seamlessly.
- **Custom Telemetry Visuals:** Line charts featuring custom line-gradients and responsive tooltips matching the dashboard theme.

---

## ⚙️ Core Modules (12 Modules)

1. **Secure Login:** Session-based authentication for administrative staff.
2. **Dashboard HUD:** KPI widgets, ChartJS orders trends, order status distribution, active SOS telemetry, and pending reviews.
3. **Customer Directory:** Seamless search and inline filters for active, inactive, and hand-preference options.
4. **Customer Detail File:** Complete user files, clinical profiles, hand configurations, scans history, and orders.
5. **Device Orders:** Simple tracking of device purchases with urgency prioritization.
6. **Order Details:** Interactive status progression controls and shipping tracking assignments.
7. **Hand Scan Reviews:** Side-by-side session review of multi-angle hand scans for customized glove tailoring.
8. **Manufacturing Pipeline:** Kanban-style pipeline tracking confirmed, processing, fabrication, and quality check stages.
9. **Shipping Dispatch:** Tracking shipment updates, courier details, and real-time transit status updates.
10. **Gestures Library:** Viewing, searching, and managing hand gesture profiles and mapped actions.
11. **Support Desk:** Categories-driven user feedback ticketing and response dispatch logs.
12. **System SOS Alerts:** Real-time emergency beacon monitor with administrative resolution logging.

---

## 🛠️ Technical Stack

- **Backend Framework:** Django (5.2.14) & Django REST Framework (3.17.1)
- **Database Model:** SQLite (Development) / PostgreSQL (Production ready)
- **Frontend Styling:** Custom Tailwind CSS (fully minified output)
- **Data Visualizations:** ChartJS (v4)
- **Package Managers:** Python venv, Node/npm

---

## 🚀 Setup & Installation

Follow these steps to set up the admin portal on your local machine:

### 1. Initialize Virtual Environment
```bash
python -m venv venv
source venv/bin/activate
```

### 2. Install Project Dependencies
```bash
pip install -r requirements.txt
npm install
```

### 3. Database Migration & Seeding
This creates the database tables and populates them with comprehensive sample data (20 users, 28 orders, 176 hand-scans, 58 gestures, support feedback tickets, and SOS alerts).
```bash
python manage.py migrate
python manage.py seed_data
```

### 4. Build Frontend Assets
Builds and minifies the custom Tailwind CSS output.
```bash
npx tailwindcss -i ./static/css/input.css -o ./static/css/output.css --minify
```

### 5. Launch the Portal
Start the development server (configured for port `8001` to prevent port collisions):
```bash
python manage.py runserver 8001
```
Login using the administrative credentials:
* **Username:** `admin`
* **Password:** `admin123`

---

## 📁 Repository Structure

```
├── core/                   # Main Django App (Models, Views, Serializers, Forms)
│   ├── management/         # Seeding commands
│   ├── api_views.py        # DRF endpoints
│   └── urls.py             # App url routing
├── glove_admin/            # Core Django Settings & Root Router
├── static/                 # Static CSS, JS, Images
│   ├── css/                # Custom input & output Tailwind CSS files
│   └── js/                 # Unified interactions script
├── templates/              # HTML Django Templates
│   ├── auth/               # Login module
│   ├── dashboard/          # HUD & metrics
│   ├── scans/              # Review workflows
│   └── base.html           # Unified UI shell
├── tailwind.config.js      # Custom theme, colors, animations configuration
├── db.sqlite3              # Dev Database
├── requirements.txt        # Python package manifests
└── package.json            # Tailwind tooling config
```
# hand_glove_admin_website
