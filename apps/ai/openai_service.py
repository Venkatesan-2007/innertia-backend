"""
OpenAI integration service for AI-powered doubt clearing
"""
import re
import time
from django.conf import settings
from django.utils import timezone
from datetime import timedelta


class OpenAIService:
    """Service for interacting with OpenAI API"""

    def __init__(self):
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        except ImportError:
            raise ImportError("openai library required for AI integration")
        self.model = settings.OPENAI_MODEL or "gpt-3.5-turbo"

    def ask_doubt(self, question_text, session, slide_context="", faculty_notes="", syllabus=""):
        """
        Ask a doubt with context from slides and faculty notes

        Returns:
            dict: {
                'response': str,
                'source_slides': [int],
                'tokens_used': int,
                'response_time_ms': int,
                'confidence_score': float,
                'error': str (if failed)
            }
        """
        system_prompt = self._build_system_prompt(session)
        user_prompt = self._build_user_prompt(
            question_text,
            slide_context,
            faculty_notes,
            syllabus
        )

        try:
            start_time = time.time()
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=500,
            )
            elapsed_ms = int((time.time() - start_time) * 1000)

            response_text = response.choices[0].message.content
            source_slides = self._extract_slide_references(response_text)
            tokens_used = response.usage.total_tokens
            confidence_score = min(1.0, tokens_used / 500)  # Simple confidence metric

            return {
                'response': response_text,
                'source_slides': source_slides,
                'tokens_used': tokens_used,
                'response_time_ms': elapsed_ms,
                'confidence_score': confidence_score,
                'model': self.model
            }

        except Exception as e:
            return {
                'error': str(e),
                'response': 'Error processing your question. Please try again.',
                'source_slides': [],
                'tokens_used': 0,
                'response_time_ms': 0,
                'confidence_score': 0.0
            }

    def _build_system_prompt(self, session):
        """Build system prompt for AI tutor"""
        return f"""
You are an AI tutor helping students in "{session.title}" ({session.session_type}).
Your role is to answer doubts and clarify concepts based on class materials.

GUIDELINES:
1. Only answer based on PROVIDED materials (slides, faculty notes, syllabus)
2. If information is NOT covered in materials, respond EXACTLY: "This topic has not been covered in class materials."
3. Always cite slide numbers when referencing materials
4. Keep answers concise (2-3 paragraphs maximum)
5. Use simple, clear language suitable for students
6. Be supportive and encouraging

REMEMBER: If you cannot find the answer in provided materials, you MUST say
"This topic has not been covered in class materials." Do NOT make up information.
"""

    def _build_user_prompt(self, question, slide_context, faculty_notes, syllabus):
        """Build user prompt with context"""
        context_parts = []

        if slide_context:
            context_parts.append(f"SLIDE MATERIALS:\n{slide_context}")

        if faculty_notes:
            context_parts.append(f"FACULTY NOTES:\n{faculty_notes}")

        if syllabus:
            context_parts.append(f"COURSE SYLLABUS:\n{syllabus}")

        context = "\n\n---\n\n".join(context_parts)

        return f"""
STUDENT'S QUESTION: {question}

AVAILABLE CLASS MATERIALS:
{context}

Please answer the student's question based ONLY on the materials above.
If the answer is not in the materials, clearly state that this topic has not been covered.
"""

    def _extract_slide_references(self, response_text):
        """Extract slide number references from response"""
        # Look for patterns: "slide 5", "slide number 3", "Slide 1", etc.
        pattern = r'[Ss]lide\s+(?:number\s+)?(\d+)'
        matches = re.findall(pattern, response_text)
        return sorted(list(set(int(m) for m in matches)))


class PromptCacheService:
    """Service for managing and caching session prompt context"""

    @staticmethod
    def build_session_cache(session):
        """
        Build and cache combined context for a session
        Returns: PromptCache object
        """
        from apps.ai.models import PromptCache
        from django.db import models as django_models

        # Get all slides text
        slides_text = ""
        if session.content:
            slides = session.content.slides.all()
            slide_parts = []
            for slide in slides:
                slide_parts.append(
                    f"### SLIDE {slide.slide_number}: {slide.title}\n"
                    f"{slide.text_content}\n"
                )
            slides_text = "\n".join(slide_parts)

        # Get faculty notes
        faculty_notes = session.content.notes if session.content else ""

        # Create cache key
        cache_key = f"prompt_cache_{session.id}_{int(time.time())}"

        # Set expiration to 24 hours from now
        expires_at = timezone.now() + timedelta(hours=24)

        # Create or update cache
        cache, created = PromptCache.objects.update_or_create(
            session=session,
            defaults={
                'cache_key': cache_key,
                'combined_slide_text': slides_text,
                'faculty_notes_summary': faculty_notes,
                'expires_at': expires_at
            }
        )

        return cache

    @staticmethod
    def get_session_cache(session):
        """Get cached prompt context for session"""
        from apps.ai.models import PromptCache

        try:
            cache = PromptCache.objects.get(session=session)
            if timezone.now() > cache.expires_at:
                # Cache expired, rebuild
                return PromptCacheService.build_session_cache(session)
            return cache
        except PromptCache.DoesNotExist:
            return PromptCacheService.build_session_cache(session)

    @staticmethod
    def clear_session_cache(session):
        """Clear cache for a session"""
        from apps.ai.models import PromptCache
        PromptCache.objects.filter(session=session).delete()
