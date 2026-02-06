from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Violation
from .serializers import ViolationSerializer, FocusEventReportSerializer, ViolationReportSerializer
from apps.exam_sessions.models import Session, SessionAttendance, FocusEvent
from apps.accounts.permissions import IsFaculty, IsStudent


class AttendanceViewSet(viewsets.ViewSet):
    """Attendance and event logging endpoints"""
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['post'])
    def focus_event(self, request):
        """Log a focus event from Electron app (Student)"""
        serializer = FocusEventReportSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        # Get current session for this student
        session_id = request.data.get('session_id')
        try:
            session = Session.objects.get(id=session_id, status='ACTIVE')
        except Session.DoesNotExist:
            return Response(
                {'detail': 'Session not found or not active.'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Get/create attendance record
        attendance, _ = SessionAttendance.objects.get_or_create(
            session=session,
            student=request.user
        )

        # Create focus event
        event = FocusEvent.objects.create(
            attendance=attendance,
            event_type=serializer.validated_data['event_type'],
            focus_before=serializer.validated_data['focus_before'],
            focus_after=serializer.validated_data['focus_after'],
            duration_unfocused=serializer.validated_data['duration_unfocused'],
            details=serializer.validated_data.get('details', {})
        )

        # Update attendance focus percentage (running average)
        events = attendance.focus_events.all()
        if events.count() > 0:
            avg_focus = sum([e.focus_after for e in events]) / events.count()
            attendance.focus_percentage = avg_focus
            attendance.save(update_fields=['focus_percentage'])

        # Check for persistent focus loss (violation)
        if (event.event_type == 'FOCUS_LOST' and
            event.duration_unfocused > 30):  # More than 30 seconds
            violation = Violation.objects.create(
                attendance=attendance,
                violation_type=event.event_type,
                severity=2 if event.duration_unfocused > 60 else 1,
                description=f"Focus lost for {event.duration_unfocused} seconds"
            )
            attendance.violation_count += 1
            attendance.save(update_fields=['violation_count'])

        return Response(
            {'message': 'Focus event logged.', 'event_id': event.id},
            status=status.HTTP_201_CREATED
        )

    @action(detail=False, methods=['post'])
    def violation(self, request):
        """Report a violation from Electron app (Student)"""
        serializer = ViolationReportSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        session_id = request.data.get('session_id')
        try:
            session = Session.objects.get(id=session_id, status='ACTIVE')
        except Session.DoesNotExist:
            return Response(
                {'detail': 'Session not found or not active.'},
                status=status.HTTP_404_NOT_FOUND
            )

        attendance, _ = SessionAttendance.objects.get_or_create(
            session=session,
            student=request.user
        )

        violation = Violation.objects.create(
            attendance=attendance,
            violation_type=serializer.validated_data['violation_type'],
            severity=serializer.validated_data['severity'],
            description=serializer.validated_data['description'],
            evidence=serializer.validated_data.get('evidence', {})
        )

        attendance.violation_count += 1
        attendance.save(update_fields=['violation_count'])

        return Response(
            {'message': 'Violation reported.', 'violation_id': violation.id},
            status=status.HTTP_201_CREATED
        )

    @action(detail=False, methods=['get'])
    def session_report(self, request):
        """Get attendance report for a session (Faculty)"""
        session_id = request.query_params.get('session_id')
        if not session_id:
            return Response(
                {'detail': 'session_id required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        session = get_object_or_404(Session, id=session_id)
        if session.faculty != request.user:
            return Response(
                {'detail': 'You can only view your own session reports.'},
                status=status.HTTP_403_FORBIDDEN
            )

        attendances = session.attendances.all()
        data = {
            'session_id': str(session.id),
            'session_title': session.title,
            'total_students': attendances.count(),
            'present_students': attendances.filter(is_present=True).count(),
            'attendances': [
                {
                    'student_id': att.student.id,
                    'student_email': att.student.email,
                    'student_name': f"{att.student.first_name} {att.student.last_name}",
                    'focus_percentage': att.focus_percentage,
                    'is_present': att.is_present,
                    'violation_count': att.violation_count,
                    'joined_at': att.joined_at,
                }
                for att in attendances
            ]
        }

        return Response(data, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'])
    def my_report(self, request):
        """Get own attendance for a session (Student)"""
        session_id = request.query_params.get('session_id')
        if not session_id:
            return Response(
                {'detail': 'session_id required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        session = get_object_or_404(Session, id=session_id)
        attendance = get_object_or_404(SessionAttendance, session=session, student=request.user)

        data = {
            'session_id': str(session.id),
            'focus_percentage': attendance.focus_percentage,
            'is_present': attendance.is_present,
            'violation_count': attendance.violation_count,
            'total_focus_time': attendance.total_focus_time,
            'total_session_time': attendance.total_session_time,
            'focus_events_count': attendance.focus_events.count(),
        }

        return Response(data, status=status.HTTP_200_OK)
