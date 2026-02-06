#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.accounts.models import College, UserProfile
from apps.exam_sessions.models import Session, SessionAttendance, FocusEvent
from apps.content.models import Content, Slide
from apps.attendance.models import Violation
from apps.analytics.models import SessionAnalytics, WebsiteUserActivity
from datetime import datetime, timedelta
import pytz

User = get_user_model()

# Clear old test data if needed
print("Creating colleges...")
colleges = []
college_data = [
    {'name': 'IIT Delhi', 'code': 'IITD'},
    {'name': 'IIT Bombay', 'code': 'IITB'},
    {'name': 'NIT Rourkee', 'code': 'NITR'}
]
for data in college_data:
    college, created = College.objects.get_or_create(
        code=data['code'],
        defaults={
            'name': data['name'],
            'address': f"{data['name']}, India",
            'established_year': 2000
        }
    )
    colleges.append(college)
    if created:
        print(f"  Created: {data['name']}")

# Create faculty users
print("\nCreating faculty users...")
faculty_users = []
for i in range(2):
    user, created = User.objects.get_or_create(
        email=f'faculty{i+1}@innertia.com',
        defaults={
            'username': f'faculty{i+1}',
            'first_name': 'Prof',
            'last_name': f'Faculty{i+1}',
            'role': 'FACULTY',
            'is_active': True,
            'is_verified': True,
            'college': colleges[i % len(colleges)],
            'department': 'Computer Science'
        }
    )
    if created:
        user.set_password('faculty123')
        user.save()
    faculty_users.append(user)
    print(f"  {user.email}")

# Create student users
print("\nCreating student users...")
student_users = []
for i in range(10):
    user, created = User.objects.get_or_create(
        email=f'student{i+1}@innertia.com',
        defaults={
            'username': f'student{i+1}',
            'first_name': 'Student',
            'last_name': f'{i+1}',
            'role': 'STUDENT',
            'is_active': True,
            'is_verified': True,
            'college': colleges[i % len(colleges)],
            'enrollment_number': f'2024{i+1:03d}',
            'department': 'Computer Science'
        }
    )
    if created:
        user.set_password('student123')
        user.save()
    student_users.append(user)

print(f"  Created {len(student_users)} students")

# Create content
print("\nCreating content...")
now = datetime.now(pytz.UTC)
contents = []
for i, faculty in enumerate(faculty_users):
    content, created = Content.objects.get_or_create(
        title=f'Data Structures - Faculty {i+1}',
        faculty=faculty,
        defaults={
            'content_type': 'PPT',
            'description': 'Comprehensive guide to data structures',
            'college': faculty.college,
            'file': f'dummy_{i}.ppt',
            'file_size': 1024*1024*5,  # 5MB
            'mime_type': 'application/vnd.ms-powerpoint',
            'total_slides': 15,
            'is_parsed': True
        }
    )
    contents.append(content)
    if created:
        print(f"  Created: {content.title}")

# Create sessions with attendance
print("\nCreating sessions with attendance data...")
for j, faculty in enumerate(faculty_users):
    for k in range(3):
        # Create sessions at different times
        scheduled_start = now - timedelta(days=k, hours=2)
        scheduled_end = scheduled_start + timedelta(hours=1)
        actual_start = scheduled_start + timedelta(minutes=5) if k == 0 else scheduled_start
        actual_end = actual_start + timedelta(minutes=60) if k == 0 else scheduled_end

        session, created = Session.objects.get_or_create(
            title=f'Data Structures Exam - Day {k+1}',
            faculty=faculty,
            defaults={
                'description': f'Exam {k+1} - Test your knowledge on data structures',
                'session_type': 'EXAM',
                'status': 'ACTIVE' if k == 0 else 'ENDED',
                'college': faculty.college,
                'content': contents[j] if j < len(contents) else None,
                'scheduled_start': scheduled_start,
                'scheduled_end': scheduled_end,
                'actual_start': actual_start if k == 0 else None,
                'actual_end': actual_end if k == 0 else None,
                'max_students': 10,
                'enable_focus_detection': True,
                'focus_threshold': 80,
                'violation_limit': 5,
                'allow_notes': True,
                'allow_doubt_clearing': True
            }
        )

        if created:
            print(f"  Created session: {session.title} (Status: {session.status})")

        # Add attendance for students
        for idx, student in enumerate(student_users[:7]):
            attendance, created = SessionAttendance.objects.get_or_create(
                session=session,
                student=student,
                defaults={
                    'is_present': idx < 5,  # First 5 are marked present
                    'total_focus_time': 3000 + (idx * 100),
                    'total_session_time': 3600,
                    'focus_percentage': 85.0 - (idx * 5),
                    'violation_count': max(0, idx - 2)
                }
            )

            # Create focus events
            if created and idx % 2 == 0:
                for event_num in range(2):
                    FocusEvent.objects.get_or_create(
                        attendance=attendance,
                        defaults={
                            'event_type': ['TAB_SWITCH', 'FOCUS_LOST', 'VIOLATION'][event_num % 3],
                            'focus_before': 100,
                            'focus_after': 70,
                            'duration_unfocused': 5,
                            'details': {'reason': 'student distraction'}
                        }
                    )

# Create session analytics
print("\nCreating session analytics...")
for session in Session.objects.all():
    attended_count = session.attendances.filter(is_present=True).count()
    analytics, created = SessionAnalytics.objects.get_or_create(
        session=session,
        defaults={
            'total_students_scheduled': session.attendances.count(),
            'total_students_attended': attended_count,
            'attendance_percentage': (attended_count / max(session.attendances.count(), 1)) * 100,
            'average_focus_time': 3000.0,
            'average_violations': 1.5,
            'average_violation_severity': 0.5,
            'total_questions_asked': 5,
            'total_ai_responses': 4,
            'avg_response_time_ms': 1200.0,
            'total_notes_taken': 10
        }
    )
    if created:
        print(f"  Created analytics for: {session.title}")

print("\nTest data seeding completed successfully!")
print(f"  - Colleges: {College.objects.count()}")
print(f"  - Faculty: {User.objects.filter(role='FACULTY').count()}")
print(f"  - Students: {User.objects.filter(role='STUDENT').count()}")
print(f"  - Sessions: {Session.objects.count()}")
print(f"  - Attendances: {SessionAttendance.objects.count()}")
print(f"  - Analytics: {SessionAnalytics.objects.count()}")
