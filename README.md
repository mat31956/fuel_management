# Government Fuel Management System

A comprehensive Django-based fuel management system for government departments. The system manages trip requests, driver assignments, and helpdesk operations across multiple departments.

## Features

### Multi-Role System
- **System Administrator** - Full control over the system, manages users, departments, and all trip requests
- **Helpdesk Staff** - Manages trip requests within their department, assigns drivers to approved trips
- **Driver** - Views assigned trips, updates trip progress, and records fuel usage
- **Passenger** - Submits trip requests, views request status and assigned driver

### Department Management
- Each department operates independently with its own helpdesk, drivers, and passengers
- Passengers register and select their department during registration
- Department-level filtering and reporting

### Trip Request Workflow
1. Passenger submits a trip request with destination, purpose, date, and priority
2. Helpdesk staff reviews the request
3. Helpdesk assigns an available driver and vehicle
4. Driver updates trip progress (en route, at pickup, in transit, completed)
5. System tracks fuel consumption and odometer readings

## Technology Stack
- Python 3.12+
- Django 4.2.7
- SQLite (default database)
- Bootstrap 5.3 with custom styling
- Bootstrap Icons

## Quick Start

### Installation
```bash
# Install dependencies
pip install django

# Run migrations
cd fuel_management
python manage.py migrate

# Seed demo data
python seed_data.py

# Start the development server
python manage.py runserver
```

### Demo Login Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | `admin` | `admin123` |
| Helpdesk | `helpdesk_hr`, `helpdesk_it`, etc. | `password123` |
| Driver | `driver1`, `driver2`, etc. | `password123` |
| Passenger | `passenger1`, `passenger2`, etc. | `password123` |

### Demo Departments
- Human Resources (HR)
- Information Technology (IT)
- Finance Department (FIN)
- Health Services (HS)
- Public Works (PW)
- Education Department (EDU)

## Project Structure

```
fuel_management/
├── fuel_management/       # Project settings and URLs
├── accounts/              # Custom user model, authentication, dashboards
│   ├── models.py          # User model with roles
│   ├── views.py           # Login, register, all dashboards
│   ├── forms.py           # Registration and user forms
│   ├── urls.py            # Account URLs
│   └── templates/         # Login, register, dashboard templates
├── departments/           # Department management
│   ├── models.py          # Department model
│   ├── views.py           # CRUD views
│   ├── forms.py           # Department form
│   └── templates/         # Department templates
├── trips/                 # Core trip management
│   ├── models.py          # TripRequest, DriverAssignment
│   ├── views.py           # Trip CRUD, driver assignment
│   ├── forms.py           # Trip and assignment forms
│   └── templates/         # Trip templates
├── templates/             # Base template, home page
├── static/                # CSS, JS files
├── seed_data.py           # Demo data generator
└── manage.py              # Django management script
```

## Key Models

### User (accounts/models.py)
- `role`: admin, helpdesk, driver, passenger
- `department`: ForeignKey to Department
- `is_available`: Driver availability status

### Department (departments/models.py)
- `name`, `code`, `description`, `location`
- Tracks active/inactive status

### TripRequest (trips/models.py)
- `ticket_number`: Auto-generated unique ID
- `passenger`, `department`, `destination`, `purpose`
- `status`: pending, approved, in_progress, completed, cancelled, rejected
- `priority`: low, normal, high, urgent
- `assigned_driver`, `assigned_by`, `assigned_at`

### DriverAssignment (trips/models.py)
- `trip_request`: One-to-one with TripRequest
- `driver`, `vehicle`
- `status`: assigned, accepted, en_route, at_pickup, in_transit, completed, cancelled
- `start_odometer`, `end_odometer`, `fuel_used`

## URL Routes

| Path | Description |
|------|-------------|
| `/` | Home page |
| `/accounts/login/` | User login |
| `/accounts/register/` | Passenger registration |
| `/accounts/logout/` | User logout |
| `/accounts/dashboard/admin/` | Admin dashboard |
| `/accounts/dashboard/helpdesk/` | Helpdesk dashboard |
| `/accounts/dashboard/driver/` | Driver dashboard |
| `/accounts/dashboard/passenger/` | Passenger dashboard |
| `/accounts/users/` | User management (admin) |
| `/accounts/users/create/` | Create user (admin) |
| `/departments/` | Department list (admin) |
| `/departments/create/` | Create department (admin) |
| `/trips/` | Trip request list |
| `/trips/create/` | New trip request |
| `/trips/<id>/` | Trip detail |
| `/trips/<id>/assign/` | Assign driver (helpdesk/admin) |
| `/admin/` | Django admin interface |

## Screenshots

The system includes a responsive Bootstrap 5 interface with:
- Clean, modern design with gradient navigation
- Sidebar navigation for authenticated users
- Statistics cards on dashboards
- Status badges for trip priorities and states
- Timeline view for trip assignment history
- Driver assignment forms on pending tickets
- Progress tracking for active trips
