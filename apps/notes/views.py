from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db.models import Q
from .models import StudentNote, NoteSyncLog
from .serializers import (
    StudentNoteSerializer,
    StudentNoteCreateUpdateSerializer,
    NoteBulkSyncSerializer,
)
from apps.exam_sessions.models import Session


class StudentNoteViewSet(viewsets.ModelViewSet):
    """Student notes management endpoints"""
    permission_classes = [IsAuthenticated]
    filterset_fields = ['session', 'slide_number']
    ordering_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

    def get_queryset(self):
        user = self.request.user
        # Students see only their own notes
        if user.role == 'STUDENT':
            return StudentNote.objects.filter(student=user)
        # Faculty can see notes for their sessions
        elif user.role == 'FACULTY':
            return StudentNote.objects.filter(session__faculty=user)
        # Admins can see all
        return StudentNote.objects.all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return StudentNoteCreateUpdateSerializer
        return StudentNoteSerializer

    def create(self, request, *args, **kwargs):
        """Create a new note"""
        session_id = request.data.get('session_id')
        try:
            session = Session.objects.get(id=session_id)
        except Session.DoesNotExist:
            return Response(
                {'detail': 'Session not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Only students in the session can create notes
        if request.user.role != 'STUDENT':
            return Response(
                {'detail': 'Only students can create notes.'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = self.get_serializer(
            data=request.data,
            context={'request': request, 'session_id': session_id}
        )
        serializer.is_valid(raise_exception=True)
        note = serializer.save(session=session, student=request.user)

        return Response(
            StudentNoteSerializer(note).data,
            status=status.HTTP_201_CREATED
        )

    def update(self, request, *args, **kwargs):
        """Update a note"""
        note = self.get_object()

        if note.student != request.user:
            return Response(
                {'detail': 'You can only edit your own notes.'},
                status=status.HTTP_403_FORBIDDEN
            )

        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        """Delete a note"""
        note = self.get_object()

        if note.student != request.user:
            return Response(
                {'detail': 'You can only delete your own notes.'},
                status=status.HTTP_403_FORBIDDEN
            )

        return super().destroy(request, *args, **kwargs)

    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search notes by keyword (semantic search)"""
        query = request.query_params.get('q', '').strip()
        if not query:
            return Response(
                {'detail': 'Search query required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Get user's notes or faculty's session notes
        if request.user.role == 'STUDENT':
            notes = StudentNote.objects.filter(student=request.user)
        elif request.user.role == 'FACULTY':
            notes = StudentNote.objects.filter(session__faculty=request.user)
        else:
            notes = StudentNote.objects.all()

        # Basic text search (can upgrade to semantic search with pgvector)
        results = notes.filter(
            Q(title__icontains=query) | Q(content__icontains=query)
        )

        serializer = StudentNoteSerializer(results, many=True)
        return Response({
            'query': query,
            'count': results.count(),
            'results': serializer.data
        })

    @action(detail=False, methods=['post'])
    def bulk_sync(self, request):
        """Bulk sync notes from Electron app"""
        serializer = NoteBulkSyncSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        session_id = request.data.get('session_id')
        try:
            session = Session.objects.get(id=session_id)
        except Session.DoesNotExist:
            return Response(
                {'detail': 'Session not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        device = serializer.validated_data['device']
        synced_count = 0
        failed_count = 0

        for note_data in serializer.validated_data['notes']:
            try:
                note, created = StudentNote.objects.update_or_create(
                    student=request.user,
                    session=session,
                    title=note_data['title'],
                    defaults={
                        'content': note_data['content'],
                        'slide_number': note_data.get('slide_number'),
                        'is_synced': True,
                    }
                )

                NoteSyncLog.objects.create(
                    note=note,
                    status='SUCCESS',
                    device=device
                )
                synced_count += 1

            except Exception as e:
                failed_count += 1

        return Response({
            'message': 'Notes synced.',
            'synced': synced_count,
            'failed': failed_count
        }, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def mark_synced(self, request, pk=None):
        """Mark a note as synced"""
        note = self.get_object()

        if note.student != request.user:
            return Response(
                {'detail': 'Access denied.'},
                status=status.HTTP_403_FORBIDDEN
            )

        from django.utils import timezone
        note.is_synced = True
        note.last_synced_at = timezone.now()
        note.save()

        device = request.data.get('device', 'unknown')
        NoteSyncLog.objects.create(
            note=note,
            status='SUCCESS',
            device=device
        )

        return Response(
            {'message': 'Note marked as synced.'},
            status=status.HTTP_200_OK
        )

    @action(detail=False, methods=['get'])
    def session_notes(self, request):
        """Get all notes for a session (Faculty only)"""
        session_id = request.query_params.get('session_id')
        if not session_id:
            return Response(
                {'detail': 'session_id required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        session = get_object_or_404(Session, id=session_id)

        if session.faculty != request.user:
            return Response(
                {'detail': 'You can only view notes for your sessions.'},
                status=status.HTTP_403_FORBIDDEN
            )

        notes = session.student_notes.all()
        serializer = StudentNoteSerializer(notes, many=True)
        return Response(serializer.data)
