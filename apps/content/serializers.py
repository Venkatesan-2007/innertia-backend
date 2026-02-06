from rest_framework import serializers
from .models import Content, Slide


class SlideSerializer(serializers.ModelSerializer):
    class Meta:
        model = Slide
        fields = [
            'id', 'slide_number', 'title', 'text_content',
            'thumbnail_url', 'slide_image_url', 'faculty_notes'
        ]
        read_only_fields = ['id', 'text_content', 'thumbnail_url', 'slide_image_url']


class ContentListSerializer(serializers.ModelSerializer):
    faculty_name = serializers.SerializerMethodField()
    college_name = serializers.CharField(source='college.name', read_only=True)

    class Meta:
        model = Content
        fields = [
            'id', 'title', 'content_type', 'faculty_name', 'college_name',
            'total_slides', 'is_parsed', 'uploaded_at'
        ]

    def get_faculty_name(self, obj):
        return f"{obj.faculty.first_name} {obj.faculty.last_name}"


class ContentDetailSerializer(serializers.ModelSerializer):
    faculty_name = serializers.SerializerMethodField()
    college_name = serializers.CharField(source='college.name', read_only=True)
    slides = SlideSerializer(many=True, read_only=True)

    class Meta:
        model = Content
        fields = [
            'id', 'title', 'description', 'content_type', 'faculty_name',
            'college_name', 'file_size', 'mime_type', 'total_slides',
            'is_parsed', 'parse_error', 'notes', 'slides', 'uploaded_at'
        ]
        read_only_fields = ['id', 'file_size', 'mime_type', 'total_slides', 'is_parsed', 'parse_error']

    def get_faculty_name(self, obj):
        return f"{obj.faculty.first_name} {obj.faculty.last_name}"


class ContentUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Content
        fields = ['title', 'description', 'content_type', 'file', 'notes']

    def validate_file(self, file):
        # Check file size
        from django.conf import settings
        if file.size > settings.MAX_UPLOAD_SIZE:
            raise serializers.ValidationError('File size too large (max 50MB).')

        # Check file type
        if file.content_type not in settings.ALLOWED_CONTENT_TYPES:
            raise serializers.ValidationError('File type not allowed. Only PPT, PPTX, and PDF.')

        return file

    def create(self, validated_data):
        validated_data['faculty'] = self.context['request'].user
        validated_data['college'] = self.context['request'].user.college
        validated_data['mime_type'] = validated_data['file'].content_type
        validated_data['file_size'] = validated_data['file'].size
        return super().create(validated_data)


class SlideFacultyNotesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Slide
        fields = ['faculty_notes']
