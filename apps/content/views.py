from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Content, Slide
from .serializers import (
    ContentListSerializer,
    ContentDetailSerializer,
    ContentUploadSerializer,
    SlideSerializer,
    SlideFacultyNotesSerializer,
)
from .parsing import ContentParserService
from apps.accounts.permissions import IsFaculty


class ContentViewSet(viewsets.ModelViewSet):
    """Content (PPT/PDF) management endpoints"""
    permission_classes = [IsAuthenticated]
    filterset_fields = ['content_type', 'college']
    ordering_fields = ['uploaded_at', 'title']
    ordering = ['-uploaded_at']

    def get_queryset(self):
        user = self.request.user
        if user.role == 'FACULTY':
            return Content.objects.filter(faculty=user)
        elif user.role in ['SUPER_ADMIN', 'COLLEGE_ADMIN']:
            if user.role == 'COLLEGE_ADMIN':
                return Content.objects.filter(college=user.college)
            return Content.objects.all()
        return Content.objects.none()

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ContentDetailSerializer
        elif self.action == 'list':
            return ContentListSerializer
        elif self.action == 'create':
            return ContentUploadSerializer
        elif self.action == 'update_slide_notes':
            return SlideFacultyNotesSerializer
        return ContentDetailSerializer

    def create(self, request, *args, **kwargs):
        """Upload new content"""
        if request.user.role != 'FACULTY':
            return Response(
                {'detail': 'Only faculty can upload content.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().create(request, *args, **kwargs)

    @action(detail=True, methods=['post'])
    def parse(self, request, pk=None):
        """Parse uploaded file to extract slides"""
        content = self.get_object()

        if content.is_parsed:
            return Response(
                {'detail': 'File already parsed.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            file_path = content.file.path
            slides_data = ContentParserService.parse_file(file_path, content.mime_type)

            # Create slide records
            for slide_data in slides_data:
                Slide.objects.create(
                    content=content,
                    slide_number=slide_data['slide_number'],
                    title=slide_data['title'],
                    text_content=slide_data['text_content']
                )

            content.total_slides = len(slides_data)
            content.is_parsed = True
            content.save(update_fields=['total_slides', 'is_parsed'])

            return Response(
                {
                    'message': 'File parsed successfully.',
                    'total_slides': content.total_slides
                },
                status=status.HTTP_200_OK
            )

        except Exception as e:
            content.parse_error = str(e)
            content.save(update_fields=['parse_error'])
            return Response(
                {'detail': f'Error parsing file: {str(e)}'},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=True, methods=['get'])
    def parse_status(self, request, pk=None):
        """Check parsing status"""
        content = self.get_object()
        return Response(
            {
                'is_parsed': content.is_parsed,
                'total_slides': content.total_slides,
                'parse_error': content.parse_error
            }
        )

    @action(detail=True, methods=['get'])
    def slides(self, request, pk=None):
        """Get all slides for content"""
        content = self.get_object()
        slides = content.slides.all()
        serializer = SlideSerializer(slides, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get', 'put'], url_path='slides/(?P<slide_number>[0-9]+)')
    def slide_detail(self, request, pk=None, slide_number=None):
        """Get or update specific slide"""
        content = self.get_object()
        slide = get_object_or_404(Slide, content=content, slide_number=slide_number)

        if request.method == 'GET':
            serializer = SlideSerializer(slide)
            return Response(serializer.data)

        # Update slide (Faculty only)
        if content.faculty != request.user:
            return Response(
                {'detail': 'Only the owner can update slides.'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = SlideFacultyNotesSerializer(
            slide,
            data=request.data,
            partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
