"""
AI analysis service for document processing and content generation.
"""

import PyPDF2
from pptx import Presentation
import io
import logging
from typing import Optional, Dict, List
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
import openai
import time

from ..core.config import settings
from ..models.document import Document
from ..models.analysis import Analysis, AnalysisType, AnalysisStatus
from ..models.user import User
from .storage_service import s3_service

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Document text extraction and processing."""
    
    @staticmethod
    def extract_text_from_pdf(file_content: bytes) -> str:
        """
        Extract text from PDF file.
        
        Args:
            file_content: PDF file content as bytes
            
        Returns:
            str: Extracted text
        """
        try:
            pdf_file = io.BytesIO(file_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            
            return text.strip()
            
        except Exception as e:
            logger.error(f"PDF text extraction failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to extract text from PDF"
            )
    
    @staticmethod
    def extract_text_from_ppt(file_content: bytes) -> str:
        """
        Extract text from PowerPoint file.
        
        Args:
            file_content: PPT file content as bytes
            
        Returns:
            str: Extracted text
        """
        try:
            ppt_file = io.BytesIO(file_content)
            presentation = Presentation(ppt_file)
            
            text = ""
            for slide in presentation.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        text += shape.text + "\n"
            
            return text.strip()
            
        except Exception as e:
            logger.error(f"PPT text extraction failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to extract text from PowerPoint"
            )
    
    @staticmethod
    def extract_document_text(document: Document) -> str:
        """
        Extract text from document based on file type.
        
        Args:
            document: Document to extract text from
            
        Returns:
            str: Extracted text
        """
        try:
            # Download file from S3
            s3_client = s3_service.s3_client
            response = s3_client.get_object(
                Bucket=document.s3_bucket,
                Key=document.s3_key
            )
            file_content = response['Body'].read()
            
            # Extract text based on file type
            if document.file_extension == '.pdf':
                return DocumentProcessor.extract_text_from_pdf(file_content)
            elif document.file_extension in ['.ppt', '.pptx']:
                return DocumentProcessor.extract_text_from_ppt(file_content)
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Unsupported file type: {document.file_extension}"
                )
                
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Document text extraction failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to extract text from document"
            )


class AIAnalysisService:
    """AI-powered document analysis service."""
    
    def __init__(self, db: Session):
        self.db = db
        
        # Initialize OpenAI client if API key is available
        if settings.openai_api_key:
            openai.api_key = settings.openai_api_key
            self.openai_available = True
        else:
            self.openai_available = False
            logger.warning("OpenAI API key not configured - AI features will use mock responses")
    
    def _call_openai_api(self, prompt: str, max_tokens: int = 1000) -> str:
        """
        Call OpenAI API with error handling.
        
        Args:
            prompt: Prompt to send to OpenAI
            max_tokens: Maximum tokens in response
            
        Returns:
            str: AI response
        """
        if not self.openai_available:
            # Return mock response for development
            return self._get_mock_response(prompt)
        
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that analyzes documents and provides educational insights."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"OpenAI API call failed: {e}")
            # Fallback to mock response
            return self._get_mock_response(prompt)
    
    def _get_mock_response(self, prompt: str) -> str:
        """
        Generate mock AI response for development.
        
        Args:
            prompt: Original prompt
            
        Returns:
            str: Mock response
        """
        if "summarize" in prompt.lower():
            return "This document covers key concepts and important information. The main topics include fundamental principles, practical applications, and relevant examples that demonstrate the core ideas presented throughout the material."
        
        elif "questions" in prompt.lower():
            return "1. What are the main concepts discussed in this document?\n2. How do these principles apply in practical situations?\n3. What are the key takeaways from this material?\n4. Can you explain the relationship between the different topics covered?\n5. What examples best illustrate the main points?"
        
        elif "videos" in prompt.lower():
            return "Introduction to Key Concepts\nPractical Applications and Examples\nAdvanced Topics and Deep Dive\nReal-world Case Studies\nSummary and Review"
        
        else:
            return "This analysis provides insights into the document content, highlighting important themes and concepts that would be valuable for further study and understanding."
    
    async def create_analysis(
        self, 
        document: Document, 
        analysis_type: str,
        user: User
    ) -> Analysis:
        """
        Create new analysis for document.
        
        Args:
            document: Document to analyze
            analysis_type: Type of analysis to perform
            user: User requesting analysis
            
        Returns:
            Analysis: Created analysis record
        """
        try:
            # Create analysis record
            analysis = Analysis(
                document_id=document.id,
                analysis_type=analysis_type,
                status=AnalysisStatus.PROCESSING,
                title=f"{analysis_type.title()} Analysis"
            )
            
            self.db.add(analysis)
            self.db.commit()
            self.db.refresh(analysis)
            
            # Extract document text
            start_time = time.time()
            document_text = DocumentProcessor.extract_document_text(document)
            
            # Perform analysis based on type
            if analysis_type == AnalysisType.SUMMARY:
                content = await self._generate_summary(document_text)
            elif analysis_type == AnalysisType.QUESTIONS:
                content = await self._generate_questions(document_text)
            elif analysis_type == AnalysisType.VIDEOS:
                content = await self._suggest_videos(document_text)
            elif analysis_type == AnalysisType.INSIGHTS:
                content = await self._generate_insights(document_text)
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Unsupported analysis type: {analysis_type}"
                )
            
            # Update analysis with results
            processing_time = int(time.time() - start_time)
            analysis.content = content
            analysis.status = AnalysisStatus.COMPLETED
            analysis.processing_time_seconds = processing_time
            analysis.word_count = len(str(content).split()) if content else 0
            analysis.confidence_score = 85  # Mock confidence score
            
            self.db.commit()
            self.db.refresh(analysis)
            
            logger.info(f"Analysis completed: {analysis.id}")
            return analysis
            
        except HTTPException:
            # Update analysis status to failed
            if 'analysis' in locals():
                analysis.status = AnalysisStatus.FAILED
                analysis.error_message = "Analysis failed"
                self.db.commit()
            raise
        except Exception as e:
            # Update analysis status to failed
            if 'analysis' in locals():
                analysis.status = AnalysisStatus.FAILED
                analysis.error_message = str(e)
                self.db.commit()
            
            logger.error(f"Analysis creation failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Analysis creation failed"
            )
    
    async def _generate_summary(self, text: str) -> Dict:
        """Generate document summary."""
        prompt = f"""
        Please provide a concise summary of the following document. Focus on the main points, key concepts, and important takeaways:

        {text[:4000]}  # Limit text to avoid token limits
        
        Provide the summary in a clear, structured format.
        """
        
        summary_text = self._call_openai_api(prompt, max_tokens=500)
        
        return {
            "summary": summary_text,
            "key_points": summary_text.split('\n')[:5],  # Extract first 5 lines as key points
            "word_count": len(text.split()),
            "estimated_reading_time": max(1, len(text.split()) // 200)  # Assume 200 words per minute
        }
    
    async def _generate_questions(self, text: str) -> Dict:
        """Generate study questions."""
        prompt = f"""
        Based on the following document, generate 5-10 study questions that would help someone understand and review the key concepts:

        {text[:4000]}
        
        Provide questions of varying difficulty levels (basic understanding, application, analysis).
        Format as a numbered list.
        """
        
        questions_text = self._call_openai_api(prompt, max_tokens=800)
        
        # Parse questions into list
        questions = []
        for line in questions_text.split('\n'):
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith('-')):
                # Remove numbering and clean up
                question = line.split('.', 1)[-1].strip() if '.' in line else line.strip('- ')
                if question:
                    questions.append(question)
        
        return {
            "questions": questions,
            "total_questions": len(questions),
            "difficulty_levels": ["Basic", "Intermediate", "Advanced"],
            "question_types": ["Comprehension", "Application", "Analysis"]
        }
    
    async def _suggest_videos(self, text: str) -> Dict:
        """Suggest related videos."""
        prompt = f"""
        Based on the following document content, suggest 5-8 educational video topics that would complement this material:

        {text[:4000]}
        
        Provide video titles that would help someone learn more about these topics.
        Focus on educational content that would be available on platforms like YouTube.
        """
        
        videos_text = self._call_openai_api(prompt, max_tokens=600)
        
        # Parse video suggestions into list
        videos = []
        for line in videos_text.split('\n'):
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith('-')):
                # Remove numbering and clean up
                video = line.split('.', 1)[-1].strip() if '.' in line else line.strip('- ')
                if video:
                    videos.append({
                        "title": video,
                        "platform": "YouTube",
                        "estimated_duration": "10-15 minutes"
                    })
        
        return {
            "videos": videos,
            "total_suggestions": len(videos),
            "platforms": ["YouTube", "Khan Academy", "Coursera"],
            "categories": ["Tutorial", "Explanation", "Deep Dive"]
        }
    
    async def _generate_insights(self, text: str) -> Dict:
        """Generate additional insights."""
        prompt = f"""
        Analyze the following document and provide key insights, themes, and actionable takeaways:

        {text[:4000]}
        
        Focus on:
        1. Main themes and concepts
        2. Practical applications
        3. Important connections between ideas
        4. Actionable insights
        """
        
        insights_text = self._call_openai_api(prompt, max_tokens=700)
        
        return {
            "insights": insights_text,
            "themes": ["Education", "Learning", "Knowledge"],
            "applications": ["Study", "Research", "Practice"],
            "complexity_level": "Intermediate"
        }
    
    def get_document_analyses(self, document: Document) -> List[Analysis]:
        """Get all analyses for a document."""
        return self.db.query(Analysis).filter(
            Analysis.document_id == document.id
        ).order_by(Analysis.created_at.desc()).all()
    
    def get_analysis_by_id(self, analysis_id: str, user: User) -> Analysis:
        """Get analysis by ID with user permission check."""
        analysis = self.db.query(Analysis).join(Document).filter(
            Analysis.id == analysis_id,
            Document.owner_id == user.id
        ).first()
        
        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analysis not found"
            )
        
        return analysis