import os
import django
import random
from datetime import datetime, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fuel_management.settings')
django.setup()

from accounts.models import User
from departments.models import Department
from trips.models import TripRequest, DriverAssignment

def create_departments():
    departments_data = [
        {'name': 'Human Resources', 'code': 'HR', 'description': 'Manages personnel and recruitment', 'location': 'Building A, Floor 1'},
        {'name': 'Information Technology', 'code': 'IT', 'description': 'IT services and infrastructure', 'location': 'Building B, Floor 2'},
        {'name': 'Finance Department', 'code': 'FIN', 'description': 'Budget and financial management', 'location': 'Building A, Floor 2'},
        {'name': 'Health Services', 'code': 'HS', 'description': 'Public health services', 'location': 'Building C, Floor 1'},
        {'name': 'Public Works', 'code': 'PW', 'description': 'Infrastructure and maintenance', 'location': 'Building D, Ground Floor'},
        {'name': 'Education Department', 'code': 'EDU', 'description': 'Educational programs and schools', 'location': 'Building A, Floor 3'},
    ]
    
    departments = []
    for data in departments_data:
        dept, created = Department.objects.get_or_create(code=data['code'], defaults=data)
        departments.append(dept)
        if created:
            print(f"Created department: {dept.name}")
        else:
            print(f"Department already exists: {dept.name}")
    
    return departments

def create_admin():
    admin, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'first_name': 'System',
            'last_name': 'Administrator',
            'email': 'admin@gov.example',
            'role': 'admin',
            'phone': '555-0100',
            'is_staff': True,
            'is_superuser': True,
        }
    )
    if created:
        admin.set_password('admin123')
        admin.save()
        print(f"Created admin user: {admin.username} (password: admin123)")
    else:
        print(f"Admin user already exists: {admin.username}")
    return admin

def create_helpdesk_staff(departments):
    helpdesk_data = [
        {'username': 'helpdesk_hr', 'first_name': 'Sarah', 'last_name': 'Johnson', 'email': 'helpdesk.hr@gov.example', 'phone': '555-0201', 'dept_index': 0},
        {'username': 'helpdesk_it', 'first_name': 'Michael', 'last_name': 'Chen', 'email': 'helpdesk.it@gov.example', 'phone': '555-0202', 'dept_index': 1},
        {'username': 'helpdesk_fin', 'first_name': 'Robert', 'last_name': 'Williams', 'email': 'helpdesk.fin@gov.example', 'phone': '555-0203', 'dept_index': 2},
        {'username': 'helpdesk_hs', 'first_name': 'Emily', 'last_name': 'Davis', 'email': 'helpdesk.hs@gov.example', 'phone': '555-0204', 'dept_index': 3},
        {'username': 'helpdesk_pw', 'first_name': 'James', 'last_name': 'Wilson', 'email': 'helpdesk.pw@gov.example', 'phone': '555-0205', 'dept_index': 4},
    ]
    
    staff = []
    for data in helpdesk_data:
        dept_idx = data.pop('dept_index')
        defaults = {
            'first_name': data['first_name'],
            'last_name': data['last_name'],
            'email': data['email'],
            'role': 'helpdesk',
            'phone': data['phone'],
            'department': departments[dept_idx],
        }
        user, created = User.objects.get_or_create(
            username=data['username'],
            defaults=defaults
        )
        if created:
            user.set_password('password123')
            user.save()
            print(f"Created helpdesk: {user.username} ({user.department.name})")
        else:
            print(f"Helpdesk already exists: {user.username}")
        staff.append(user)
    return staff

def create_drivers(departments):
    driver_data = [
        {'username': 'driver1', 'first_name': 'John', 'last_name': 'Smith', 'email': 'driver1@gov.example', 'phone': '555-0301', 'dept_index': 0},
        {'username': 'driver2', 'first_name': 'Maria', 'last_name': 'Garcia', 'email': 'driver2@gov.example', 'phone': '555-0302', 'dept_index': 1},
        {'username': 'driver3', 'first_name': 'David', 'last_name': 'Brown', 'email': 'driver3@gov.example', 'phone': '555-0303', 'dept_index': 2},
        {'username': 'driver4', 'first_name': 'Lisa', 'last_name': 'Anderson', 'email': 'driver4@gov.example', 'phone': '555-0304', 'dept_index': 3},
        {'username': 'driver5', 'first_name': 'Kevin', 'last_name': 'Martinez', 'email': 'driver5@gov.example', 'phone': '555-0305', 'dept_index': 4},
        {'username': 'driver6', 'first_name': 'Amanda', 'last_name': 'Taylor', 'email': 'driver6@gov.example', 'phone': '555-0306', 'dept_index': 0},
    ]
    
    drivers = []
    for data in driver_data:
        dept_idx = data.pop('dept_index')
        defaults = {
            'first_name': data['first_name'],
            'last_name': data['last_name'],
            'email': data['email'],
            'role': 'driver',
            'phone': data['phone'],
            'department': departments[dept_idx],
            'is_available': True,
        }
        user, created = User.objects.get_or_create(
            username=data['username'],
            defaults=defaults
        )
        if created:
            user.set_password('password123')
            user.save()
            print(f"Created driver: {user.username} ({user.department.name})")
        else:
            print(f"Driver already exists: {user.username}")
        drivers.append(user)
    return drivers

def create_passengers(departments):
    passenger_data = [
        {'username': 'passenger1', 'first_name': 'Jennifer', 'last_name': 'Lee', 'email': 'passenger1@gov.example', 'phone': '555-0401', 'dept_index': 0},
        {'username': 'passenger2', 'first_name': 'Christopher', 'last_name': 'White', 'email': 'passenger2@gov.example', 'phone': '555-0402', 'dept_index': 1},
        {'username': 'passenger3', 'first_name': 'Michelle', 'last_name': 'Harris', 'email': 'passenger3@gov.example', 'phone': '555-0403', 'dept_index': 2},
        {'username': 'passenger4', 'first_name': 'Daniel', 'last_name': 'Clark', 'email': 'passenger4@gov.example', 'phone': '555-0404', 'dept_index': 3},
        {'username': 'passenger5', 'first_name': 'Stephanie', 'last_name': 'Lewis', 'email': 'passenger5@gov.example', 'phone': '555-0405', 'dept_index': 4},
        {'username': 'passenger6', 'first_name': 'Andrew', 'last_name': 'Walker', 'email': 'passenger6@gov.example', 'phone': '555-0406', 'dept_index': 5},
    ]
    
    passengers = []
    for data in passenger_data:
        dept_idx = data.pop('dept_index')
        defaults = {
            'first_name': data['first_name'],
            'last_name': data['last_name'],
            'email': data['email'],
            'role': 'passenger',
            'phone': data['phone'],
            'department': departments[dept_idx],
        }
        user, created = User.objects.get_or_create(
            username=data['username'],
            defaults=defaults
        )
        if created:
            user.set_password('password123')
            user.save()
            print(f"Created passenger: {user.username} ({user.department.name})")
        else:
            print(f"Passenger already exists: {user.username}")
        passengers.append(user)
    return passengers

def create_trip_requests(passengers, departments, drivers):
    destinations = [
        'City Hall',
        'Regional Office North',
        'Public Hospital',
        'School District Office',
        'Highway Maintenance Depot',
        'Emergency Operations Center',
        'Water Treatment Facility',
        'Community Center',
        'Police Headquarters',
        'Fire Station #3',
    ]
    
    purposes = [
        'Attend monthly inter-departmental meeting',
        'Inspect infrastructure project site',
        'Deliver important documents',
        'Conduct training session',
        'Emergency response coordination',
        'Pick up equipment and supplies',
        'Site survey for new project',
        'Meet with contractors',
        'Deliver payroll documents',
        'Health and safety inspection',
    ]
    
    statuses = ['pending', 'approved', 'in_progress', 'completed', 'cancelled']
    priorities = ['low', 'normal', 'high', 'urgent']
    
    # Create 20 trip requests
    for i in range(20):
        passenger = random.choice(passengers)
        dept = passenger.department or random.choice(departments)
        
        # Generate a future or past date
        days_offset = random.randint(-5, 10)
        date_needed = datetime.now() + timedelta(days=days_offset)
        
        status = random.choice(statuses)
        priority = random.choice(priorities)
        
        trip = TripRequest.objects.create(
            passenger=passenger,
            department=dept,
            destination=random.choice(destinations),
            purpose=random.choice(purposes),
            pickup_location='Main Office' if random.random() > 0.3 else 'Branch Office',
            date_needed=date_needed,
            estimated_duration=random.choice(['2 hours', '4 hours', '1 day', '30 minutes']),
            num_passengers=random.randint(1, 4),
            status=status,
            priority=priority,
            special_requests=random.choice([None, 'Need wheelchair access', 'Large cargo space required', 'Early morning preferred']),
        )
        print(f"Created trip request: {trip.ticket_number} - {trip.destination} ({status})")
        
        # If status is approved, in_progress, or completed, assign a driver
        if status in ['approved', 'in_progress', 'completed']:
            driver = random.choice(drivers)
            if driver.department == dept:
                trip.assigned_driver = driver
                trip.save()
                
                assignment_status = 'assigned'
                if status == 'in_progress':
                    assignment_status = 'en_route'
                elif status == 'completed':
                    assignment_status = 'completed'
                
                DriverAssignment.objects.create(
                    trip_request=trip,
                    driver=driver,
                    vehicle=f"GOV-{random.randint(1000, 9999)}",
                    status=assignment_status,
                    start_odometer=random.randint(10000, 50000) if status == 'completed' else None,
                    end_odometer=random.randint(50001, 60000) if status == 'completed' else None,
                    fuel_used=round(random.uniform(5, 50), 2) if status == 'completed' else None,
                )
                
                if status != 'completed':
                    driver.is_available = False
                    driver.save()
                
                print(f"  -> Assigned driver: {driver.username}")

if __name__ == '__main__':
    print("Seeding database...")
    print("=" * 50)
    
    departments = create_departments()
    admin = create_admin()
    helpdesk = create_helpdesk_staff(departments)
    drivers = create_drivers(departments)
    passengers = create_passengers(departments)
    create_trip_requests(passengers, departments, drivers)
    
    print("=" * 50)
    print("Database seeded successfully!")
    print()
    print("Login credentials:")
    print("  Admin:     username=admin,        password=admin123")
    print("  Helpdesk:  username=helpdesk_*,   password=password123")
    print("  Driver:    username=driver*,      password=password123")
    print("  Passenger: username=passenger*,   password=password123")
