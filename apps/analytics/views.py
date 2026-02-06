from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Avg, Count, Q
from django.utils import timezone
from datetime import timedelta
from .models import SessionAnalytics, WebsiteUserActivity
from .serializers import SessionAnalyticsSerializer, WebsiteUserActivitySerializer
from apps.exam_sessions.models import Session, SessionAttendance
from apps.attendance.models import Violation
from apps.ai.models import Question
from apps.accounts.permissions import IsFaculty


class AnalyticsViewSet(viewsets.ViewSet):
    """Analytics and reporting endpoints"""
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['get'])
    def faculty_sessions(self, request):
        """Get analytics for faculty's sessions"""
        sessions = Session.objects.filter(faculty=request.user)

        analytics_data = []
        for session in sessions:
            attendances = session.attendances.all()
            total_students_attended = attendances.filter(is_present=True).count()

            analytics_data.append({
                'session_id': str(session.id),
                'session_title': session.title,
                'status': session.status,
                'total_attendees': attendances.count(),
                'present_count': total_students_attended,
                'attendance_rate': (
                    (total_students_attended / attendances.count() * 100)
                    if attendances.count() > 0 else 0
                ),
                'avg_focus_percentage': attendances.aggregate(
                    avg=Avg('focus_percentage')
                )['avg'] or 0,
                'total_violations': Violation.objects.filter(
                    attendance__session=session
                ).count(),
                'total_questions': session.student_questions.count(),
                'session_date': session.scheduled_start.date(),
            })

        return Response({
            'session_count': len(analytics_data),
            'sessions': analytics_data
        })

    @action(detail=False, methods=['get'])
    def faculty_students(self, request):
        """Get student performance analytics (Faculty)"""
        # Get all students in faculty's sessions
        sessions = Session.objects.filter(faculty=request.user)
        attendances = SessionAttendance.objects.filter(session__in=sessions)

        student_data = []
        for attendance in attendances.distinct('student'):
            student = attendance.student
            student_attendances = attendances.filter(student=student)

            total_sessions = student_attendances.count()
            present_sessions = student_attendances.filter(is_present=True).count()

            student_data.append({
                'student_id': str(student.id),
                'student_email': student.email,
                'student_name': f"{student.first_name} {student.last_name}",
                'total_sessions': total_sessions,
                'present_sessions': present_sessions,
                'attendance_rate': (
                    (present_sessions / total_sessions * 100)
                    if total_sessions > 0 else 0
                ),
                'avg_focus': student_attendances.aggregate(
                    avg=Avg('focus_percentage')
                )['avg'] or 0,
                'total_violations': Violation.objects.filter(
                    attendance__student=student
                ).count(),
            })

        return Response({
            'student_count': len(student_data),
            'students': student_data
        })

    @action(detail=False, methods=['get'])
    def faculty_violations(self, request):
        """Get violation patterns for faculty's sessions"""
        sessions = Session.objects.filter(faculty=request.user)
        violations = Violation.objects.filter(attendance__session__in=sessions)

        # Aggregate by type
        violation_types = {}
        for violation in violations:
            vtype = violation.violation_type
            if vtype not in violation_types:
                violation_types[vtype] = 0
            violation_types[vtype] += 1

        # By severity
        severity_counts = {}
        for violation in violations:
            severity = violation.severity
            if severity not in severity_counts:
                severity_counts[severity] = 0
            severity_counts[severity] += 1

        return Response({
            'total_violations': violations.count(),
            'by_type': violation_types,
            'by_severity': severity_counts,
            'violations_reviewed': violations.filter(is_reviewed=True).count(),
        })

    @action(detail=False, methods=['get'])
    def faculty_ai_usage(self, request):
        """Get AI doubt clearing usage analytics"""
        sessions = Session.objects.filter(faculty=request.user)
        questions = Question.objects.filter(session__in=sessions)

        answered = questions.filter(status='ANSWERED').count()
        failed = questions.filter(status='FAILED').count()

        return Response({
            'total_questions': questions.count(),
            'answered': answered,
            'failed': failed,
            'success_rate': (
                (answered / questions.count() * 100)
                if questions.count() > 0 else 0
            ),
            'avg_response_time_ms': (
                questions.filter(
                    response__isnull=False
                ).aggregate(
                    avg=Avg('response__response_time_ms')
                )['avg'] or 0
            ),
        })

    @action(detail=False, methods=['get'])
    def admin_overview(self, request):
        """Get system overview (Admin only)"""
        if request.user.role not in ['SUPER_ADMIN', 'COLLEGE_ADMIN']:
            return Response(
                {'detail': 'Admin access required.'},
                status=status.HTTP_403_FORBIDDEN
            )

        if request.user.role == 'COLLEGE_ADMIN':
            sessions = Session.objects.filter(college=request.user.college)
        else:
            sessions = Session.objects.all()

        return Response({
            'total_sessions': sessions.count(),
            'active_sessions': sessions.filter(status='ACTIVE').count(),
            'total_students': SessionAttendance.objects.filter(
                session__in=sessions
            ).values('student').distinct().count(),
            'total_questions': Question.objects.filter(
                session__in=sessions
            ).count(),
            'total_violations': Violation.objects.filter(
                attendance__session__in=sessions
            ).count(),
        })

    @action(detail=False, methods=['get'])
    def admin_attendance_trends(self, request):
        """Get attendance trends for past 30 days (Admin)"""
        if request.user.role not in ['SUPER_ADMIN', 'COLLEGE_ADMIN']:
            return Response(
                {'detail': 'Admin access required.'},
                status=status.HTTP_403_FORBIDDEN
            )

        # Get last 30 days of data
        thirty_days_ago = timezone.now() - timedelta(days=30)

        if request.user.role == 'COLLEGE_ADMIN':
            sessions = Session.objects.filter(college=request.user.college)
        else:
            sessions = Session.objects.all()

        sessions = sessions.filter(actual_end__gte=thirty_days_ago)
        attendances = SessionAttendance.objects.filter(session__in=sessions)

        total_attendances = attendances.count()
        present_count = attendances.filter(is_present=True).count()

        return Response({
            'period': '30_days',
            'total_attendances': total_attendances,
            'present_attendances': present_count,
            'overall_attendance_rate': (
                (present_count / total_attendances * 100)
                if total_attendances > 0 else 0
            ),
            'avg_focus_percentage': attendances.aggregate(
                avg=Avg('focus_percentage')
            )['avg'] or 0,
        })

    @action(detail=False, methods=['get'])
    def admin_anonymous_trends(self, request):
        """Get anonymous trends (Admin only)"""
        if request.user.role not in ['SUPER_ADMIN', 'COLLEGE_ADMIN']:
            return Response(
                {'detail': 'Admin access required.'},
                status=status.HTTP_403_FORBIDDEN
            )

        trends = WebsiteUserActivity.objects.filter(
            date__gte=timezone.now().date() - timedelta(days=30)
        ).order_by('-date')

        serializer = WebsiteUserActivitySerializer(trends, many=True)
        return Response(serializer.data)
