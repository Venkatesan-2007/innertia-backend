# Database Management Commands

## Overview
This directory contains custom Django management commands for Innertia database operations.

---

## Available Commands

### `show_database`
Display complete database schema with table structure and record counts.

**Usage:**
```bash
python manage.py show_database
```

**What it shows:**
- ✅ All database tables organized by category
- ✅ Table column names, types, and constraints
- ✅ Primary key indicators [PK]
- ✅ Null/Not-Null constraints
- ✅ Row count per table
- ✅ Total records summary
- ✅ Data distribution visualization

**Output Categories:**
```
[TABLE GROUP] Accounts & Users
├── accounts_college          (3 rows)
├── accounts_user             (13 rows)
├── accounts_userprofile      (13 rows)
└── ...

[TABLE GROUP] Content Management
├── content_content           (2 rows)
├── content_slide             (0 rows)
└── ...

[TABLE GROUP] Exam Sessions
├── exam_sessions_session     (6 rows)
├── exam_sessions_sessionattendance  (42 rows)
├── exam_sessions_focusevent  (24 rows)
└── ...

[TABLE GROUP] AI & Doubts
├── ai_question               (0 rows)
├── ai_airesponse             (0 rows)
└── ai_promptcache            (0 rows)

[TABLE GROUP] Notes & Syncing
├── notes_studentnote         (0 rows)
├── notes_notesynclog         (0 rows)
└── ...

[TABLE GROUP] Attendance & Violations
├── attendance_violation      (0 rows)
└── ...

[TABLE GROUP] Analytics
├── analytics_sessionanalytics (6 rows)
├── analytics_websiteuseractivity (0 rows)
└── ...

[TABLE GROUP] Django Core
├── auth_permission          (84 rows)
├── django_content_type      (21 rows)
├── django_migrations        (25 rows)
└── ...
```

---

## Database Summary

### Live Data (as of last command run)
```
[+] Total Tables: 25
[+] Total Records: 239
[+] Database File: db.sqlite3
[+] Database Type: SQLite (Development)

Data Breakdown:
├── Accounts & Users: 29 records
├── Content Management: 2 records
├── Exam Sessions: 72 records (6 sessions + 42 attendance + 24 focus events)
├── AI & Doubts: 0 records (empty)
├── Notes & Syncing: 0 records (empty)
├── Attendance & Violations: 0 records (empty)
├── Analytics: 6 records
└── Django Core: 130 records (system)
```

### Table Details
- **Accounts & Users**: User profiles, colleges, roles
- **Content Management**: Course materials (PPT, PDF), slides with embeddings
- **Exam Sessions**: Active sessions, student attendance, focus monitoring
- **AI & Doubts**: Student questions, AI responses, prompt caching
- **Notes & Syncing**: Student notes with embeddings, sync logs
- **Attendance & Violations**: Recorded violations with evidence
- **Analytics**: Session performance metrics

---

## Viewing Specific Tables

To view data in a specific table, use Django shell:

```bash
python manage.py shell
```

Then:
```python
# Example: View all users
from apps.accounts.models import User
for user in User.objects.all():
    print(f"ID: {user.id}, Email: {user.email}, Role: {user.role}")

# Example: View session statistics
from apps.analytics.models import SessionAnalytics
for stat in SessionAnalytics.objects.all():
    print(f"Session: {stat.session_id}, Attendance: {stat.attendance_percentage}%")

# Example: View focus events
from apps.exam_sessions.models import FocusEvent
for event in FocusEvent.objects.all():
    print(f"Type: {event.event_type}, Before: {event.focus_before}% -> After: {event.focus_after}%")
```

---

## Key Features

✅ **Color-coded output** - Different colors for different information types
✅ **Categorized display** - Tables grouped by functional area
✅ **Column constraints** - Shows [PK] for primary keys, nullability
✅ **Record counts** - Visual bar representation of data distribution
✅ **Fresh data** - Shows live counts from current database
✅ **Database stats** - Total tables and records summary

---

## Database Structure

### Core Tables with Data:
1. **accounts_college** (3 records)
   - IIT Delhi, IIT Bombay, NIT Rourkee

2. **accounts_user** (13 records)
   - 1 Super Admin, 2 Faculty, 2 College Admins, 8 Students

3. **accounts_userprofile** (13 records)
   - User profile meta data

4. **exam_sessions_session** (6 records)
   - Data Structures Exam sessions (Day 1, 2, 3)

5. **exam_sessions_sessionattendance** (42 records)
   - Student attendance per session (with focus %)

6. **exam_sessions_focusevent** (24 records)
   - Focus tracking events (tab switches, focus changes)

7. **analytics_sessionanalytics** (6 records)
   - Session performance metrics

### Empty Tables (Ready for use):
- content_slide, ai_question, ai_airesponse
- ai_promptcache, notes_studentnote, notes_notesynclog
- attendance_violation, analytics_websiteuseractivity

---

## Running the Backend

```bash
cd innertia-backend
python manage.py runserver 0.0.0.0:8000
```

Then in another terminal:
```bash
python manage.py show_database
```

---

## Notes

- Command uses **colorama** for colored terminal output
- Works with SQLite (development) and PostgreSQL (production)
- Automatically handles Windows/Linux/Mac terminal encoding
- All timestamps are in UTC
- Records are fetched from live database file

---

Created: 2025-02-06
Last Updated: 2025-02-06
