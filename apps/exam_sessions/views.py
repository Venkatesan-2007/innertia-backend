from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Q, Avg, F, Count
from django.core.cache import cache
from .models import Session, SessionAttendance, FocusEvent
from .serializers import (
    SessionListSerializer,
    SessionDetailSerializer,
    SessionCreateUpdateSerializer,
    SessionAttendanceSerializer,
    FocusEventSerializer,
)
from apps.accounts.permissions import IsFaculty, IsStudent


class SessionViewSet(viewsets.ModelViewSet):
    """Session management endpoints"""
    permission_classes = [IsAuthenticated]
    filterset_fields = ['status', 'session_type', 'college']
    ordering_fields = ['scheduled_start', 'created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        user = self.request.user
        if user.role == 'FACULTY':
            return Session.objects.filter(faculty=user)
        elif user.role in ['SUPER_ADMIN', 'COLLEGE_ADMIN']:
            if user.role == 'COLLEGE_ADMIN':
                return Session.objects.filter(college=user.college)
            return Session.objects.all()
        return Session.objects.none()

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return SessionDetailSerializer
        elif self.action == 'list':
            return SessionListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return SessionCreateUpdateSerializer
        return SessionDetailSerializer

    def create(self, request, *args, **kwargs):
        """Create a new session (Faculty only)"""
        if request.user.role != 'FACULTY':
            return Response(
                {'detail': 'Only faculty can create sessions.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().create(request, *args, **kwargs)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsFaculty])
    def start(self, request, pk=None):
        """Start a session"""
        session = self.get_object()
        if session.faculty != request.user:
            return Response(
                {'detail': 'You can only start your own sessions.'},
                status=status.HTTP_403_FORBIDDEN
            )

        if session.status == 'ACTIVE':
            return Response(
                {'detail': 'Session is already active.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        session.status = 'ACTIVE'
        session.actual_start = timezone.now()
        session.save(update_fields=['status', 'actual_start', 'updated_at'])

        # Cache current slide index
        cache.set(f'session:{session.id}:current_slide', session.current_slide_index, timeout=3600*24)

        return Response(
            {'message': 'Session started.', 'data': SessionDetailSerializer(session).data},
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsFaculty])
    def end(self, request, pk=None):
        """End a session"""
        session = self.get_object()
        if session.faculty != request.user:
            return Response(
                {'detail': 'You can only end your own sessions.'},
                status=status.HTTP_403_FORBIDDEN
            )

        if session.status != 'ACTIVE':
            return Response(
                {'detail': 'Session is not active.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        session.status = 'ENDED'
        session.actual_end = timezone.now()
        session.save(update_fields=['status', 'actual_end', 'updated_at'])

        # Calculate attendance for all students
        self._calculate_session_attendance(session)

        # Clear cache
        cache.delete(f'session:{session.id}:current_slide')

        return Response(
            {'message': 'Session ended.', 'data': SessionDetailSerializer(session).data},
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['get', 'post'], permission_classes=[IsAuthenticated])
    def current_slide(self, request, pk=None):
        """Get or set current slide (Faculty sets, students get)"""
        session = self.get_object()

        # Get current slide
        if request.method == 'GET':
            current_slide = cache.get(f'session:{session.id}:current_slide', session.current_slide_index)
            return Response(
                {'current_slide_index': current_slide},
                status=status.HTTP_200_OK
            )

        # Set current slide (Faculty only)
        if session.faculty != request.user:
            return Response(
                {'detail': 'Only the faculty can update the slide.'},
                status=status.HTTP_403_FORBIDDEN
            )

        slide_index = request.data.get('slide_index', 0)
        if slide_index < 0:
            return Response(
                {'detail': 'Invalid slide index.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        session.current_slide_index = slide_index
        session.save(update_fields=['current_slide_index', 'updated_at'])
        cache.set(f'session:{session.id}:current_slide', slide_index, timeout=None)

        return Response(
            {'message': 'Slide updated.', 'current_slide_index': slide_index},
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsFaculty])
    def enroll_student(self, request, pk=None):
        """Manually enroll a student"""
        session = self.get_object()
        if session.faculty != request.user:
            return Response(
                {'detail': 'Only faculty can enroll students.'},
                status=status.HTTP_403_FORBIDDEN
            )

        student_id = request.data.get('student_id')
        try:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            student = User.objects.get(id=student_id, role='STUDENT')
        except:
            return Response(
                {'detail': 'Student not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        attendance, created = SessionAttendance.objects.get_or_create(
            session=session,
            student=student
        )

        return Response(
            {'message': 'Student enrolled.', 'created': created},
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
        )

    @action(detail=True, methods=['get'])
    def attendance(self, request, pk=None):
        """Get session attendance report (Faculty only)"""
        session = self.get_object()
        if session.faculty != request.user:
            return Response(
                {'detail': 'You can only view your own session attendance.'},
                status=status.HTTP_403_FORBIDDEN
            )

        attendances = session.attendances.all()
        serializer = SessionAttendanceSerializer(attendances, many=True)
        return Response(serializer.data)

    def _calculate_session_attendance(self, session):
        """Calculate attendance for all students in session"""
        attendances = session.attendances.all()
        for attendance in attendances:
            # Calculate total focus time and session time
            events = attendance.focus_events.all()
            total_session_time = int((session.actual_end - session.actual_start).total_seconds())

            if events.exists():
                total_focus_time = sum([
                    event.duration_unfocused * (event.focus_after / 100)
                    for event in events
                ]) + (total_session_time - sum([e.duration_unfocused for e in events]))
            else:
                total_focus_time = total_session_time

            attendance.total_focus_time = int(total_focus_time)
            attendance.total_session_time = total_session_time
            attendance.focus_percentage = (
                (total_focus_time / total_session_time * 100) if total_session_time > 0 else 100.0
            )
            attendance.save()
            attendance.calculate_attendance()
