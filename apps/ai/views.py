from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Question, AIResponse
from .serializers import (
    QuestionListSerializer,
    QuestionDetailSerializer,
    QuestionSubmitSerializer,
    AnswerFeedbackSerializer,
    AIResponseSerializer,
)
from .openai_service import OpenAIService, PromptCacheService
from apps.exam_sessions.models import Session
from apps.accounts.permissions import IsStudent, IsFaculty


class AIDViewSet(viewsets.ViewSet):
    """AI doubt clearing endpoints"""
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['post'])
    def ask_question(self, request):
        """Submit a question and get AI response"""
        serializer = QuestionSubmitSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        # Get session
        session_id = serializer.validated_data['session_id']
        try:
            session = Session.objects.get(id=session_id)
        except Session.DoesNotExist:
            return Response(
                {'detail': 'Session not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Create question
        question = Question.objects.create(
            session=session,
            student=request.user,
            question_text=serializer.validated_data['question_text'],
            question_type=serializer.validated_data.get('question_type', 'GENERAL'),
            slide_number=serializer.validated_data.get('slide_number')
        )

        # Get context from cache
        cache = PromptCacheService.get_session_cache(session)
        slide_context = cache.combined_slide_text
        faculty_notes = cache.faculty_notes_summary

        # Get AI response
        ai_service = OpenAIService()
        result = ai_service.ask_doubt(
            question_text=question.question_text,
            session=session,
            slide_context=slide_context,
            faculty_notes=faculty_notes
        )

        if 'error' in result:
            question.status = 'FAILED'
            question.save()
            return Response(
                {'detail': result['error']},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Store response
        response_obj = AIResponse.objects.create(
            question=question,
            response_text=result['response'],
            source_slides=result['source_slides'],
            confidence_score=result.get('confidence_score', 0.0),
            tokens_used=result.get('tokens_used'),
            response_time_ms=result.get('response_time_ms'),
            openai_model=result.get('model', 'gpt-3.5-turbo')
        )

        question.status = 'ANSWERED'
        question.save()

        return Response(
            {
                'question_id': str(question.id),
                'response': AIResponseSerializer(response_obj).data
            },
            status=status.HTTP_201_CREATED
        )

    @action(detail=False, methods=['get'])
    def get_question(self, request):
        """Get a specific question and response"""
        question_id = request.query_params.get('question_id')
        if not question_id:
            return Response(
                {'detail': 'question_id required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        question = get_object_or_404(Question, id=question_id)

        # Check permission
        if question.student != request.user and request.user.role not in ['FACULTY', 'SUPER_ADMIN']:
            return Response(
                {'detail': 'Access denied.'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = QuestionDetailSerializer(question)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def session_questions(self, request):
        """Get all questions for a session"""
        session_id = request.query_params.get('session_id')
        if not session_id:
            return Response(
                {'detail': 'session_id required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        session = get_object_or_404(Session, id=session_id)

        # Check permission
        if session.faculty != request.user and request.user.role not in ['SUPER_ADMIN', 'COLLEGE_ADMIN']:
            return Response(
                {'detail': 'Access denied.'},
                status=status.HTTP_403_FORBIDDEN
            )

        questions = session.student_questions.all()
        serializer = QuestionListSerializer(questions, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def feedback(self, request):
        """Provide feedback on AI response"""
        serializer = AnswerFeedbackSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        response_id = request.data.get('response_id')
        response_obj = get_object_or_404(AIResponse, id=response_id)

        # Check permission - only student who asked can feedback
        if response_obj.question.student != request.user:
            return Response(
                {'detail': 'Access denied.'},
                status=status.HTTP_403_FORBIDDEN
            )

        response_obj.is_helpful = serializer.validated_data['is_helpful']
        response_obj.feedback_count += 1
        response_obj.save()

        return Response(
            {'message': 'Feedback recorded.'},
            status=status.HTTP_200_OK
        )

    @action(detail=False, methods=['post'])
    def rebuild_cache(self, request):
        """Rebuild prompt cache for a session (Faculty)"""
        session_id = request.data.get('session_id')
        if not session_id:
            return Response(
                {'detail': 'session_id required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        session = get_object_or_404(Session, id=session_id)

        if session.faculty != request.user:
            return Response(
                {'detail': 'Only faculty can rebuild cache for their sessions.'},
                status=status.HTTP_403_FORBIDDEN
            )

        cache = PromptCacheService.build_session_cache(session)
        return Response(
            {'message': 'Cache rebuilt.', 'cache_key': cache.cache_key},
            status=status.HTTP_200_OK
        )
