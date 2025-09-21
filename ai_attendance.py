import json
import logging
import os
import tempfile
import streamlit as st
from google import genai
from google.genai import types
from pydantic import BaseModel
from typing import List

# Using the python_gemini integration - Gemini model series is "gemini-2.5-flash" or "gemini-2.5-pro"
# do not change this unless explicitly requested by the user
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

class AttendanceResult(BaseModel):
    """Structure for attendance parsing results"""
    detected_roll_numbers: List[int]
    confidence_score: float
    notes: str

def analyze_attendance_sheet(uploaded_file):
    """
    Analyze an uploaded attendance sheet image using Gemini AI
    to detect roll numbers from signatures or written text
    """
    if not uploaded_file:
        return None
    
    try:
        # Check if API key is available
        if not os.environ.get("GEMINI_API_KEY"):
            st.error("Gemini API key not configured. Please add GEMINI_API_KEY to your environment.")
            return None
        
        # Get image bytes directly from uploaded file
        image_bytes = uploaded_file.getvalue()
        
        # Create a detailed prompt for attendance sheet analysis
        prompt = """
        You are an expert at analyzing attendance sheets and extracting student roll numbers.
        
        Analyze this attendance sheet image and:
        1. Look for student roll numbers (typically 4-digit numbers like 1001, 1002, etc.)
        2. These numbers might be written next to signatures, in columns, or as part of a list
        3. Focus on numbers that appear to be student identifiers (usually in the range 1000-9999)
        4. Ignore other numbers like dates, page numbers, or class codes
        5. Only include numbers that you're confident are student roll numbers
        
        Return your response in JSON format with:
        - detected_roll_numbers: array of integer roll numbers found
        - confidence_score: float between 0.0 and 1.0 indicating your confidence
        - notes: brief description of what you found and any observations
        
        Example response:
        {
            "detected_roll_numbers": [1001, 1002, 1005, 1008],
            "confidence_score": 0.85,
            "notes": "Found 4 roll numbers clearly written next to signatures in the attendance sheet"
        }
        """
        
        # Get correct mime type from uploaded file
        mime_type = uploaded_file.type if uploaded_file.type else "image/jpeg"
        
        # Call Gemini API with image analysis (using supported model)
        response = client.models.generate_content(
            model="gemini-1.5-pro",
            contents=[
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type=mime_type,
                ),
                prompt
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
            ),
        )
        
        # No cleanup needed since we're not using temp files
        
        # Enhanced response parsing with fallbacks
        response_text = None
        
        # Try multiple ways to get the response
        if hasattr(response, 'parsed') and response.parsed:
            try:
                return AttendanceResult(**response.parsed)
            except:
                pass
        
        if response.text:
            response_text = response.text
        elif hasattr(response, 'output_text') and response.output_text:
            response_text = response.output_text
        
        if response_text:
            try:
                # Handle potential JSON fencing
                if response_text.startswith('```json'):
                    response_text = response_text.split('```json')[1].split('```')[0]
                elif response_text.startswith('```'):
                    response_text = response_text.split('```')[1].split('```')[0]
                
                result_data = json.loads(response_text)
                
                # Validate and normalize the structure
                if 'detected_roll_numbers' not in result_data:
                    result_data['detected_roll_numbers'] = []
                if 'confidence_score' not in result_data:
                    result_data['confidence_score'] = 0.5
                if 'notes' not in result_data:
                    result_data['notes'] = 'Analysis completed'
                
                # Ensure roll numbers are integers and confidence is in valid range
                result_data['detected_roll_numbers'] = [int(x) for x in result_data['detected_roll_numbers'] if str(x).isdigit()]
                result_data['confidence_score'] = max(0.0, min(1.0, float(result_data['confidence_score'])))
                
                return AttendanceResult(**result_data)
                
            except (json.JSONDecodeError, ValueError, TypeError) as e:
                st.error(f"Failed to parse AI response: {str(e)}")
                logging.error(f"AI response parsing error: {e}, response: {response_text[:200]}")
                return None
        else:
            st.error("Failed to analyze attendance sheet - empty response")
            return None
            
    except Exception as e:
        st.error(f"Error analyzing attendance sheet: {str(e)}")
        logging.error(f"Attendance analysis error: {e}")
        # No cleanup needed since we're not using temp files
        pass
        return None

def validate_roll_numbers(detected_numbers, known_student_rolls):
    """
    Validate detected roll numbers against known students in the database
    Returns filtered list of valid roll numbers and warnings for invalid ones
    """
    valid_rolls = []
    invalid_rolls = []
    
    for roll in detected_numbers:
        if roll in known_student_rolls:
            valid_rolls.append(roll)
        else:
            invalid_rolls.append(roll)
    
    return valid_rolls, invalid_rolls

def format_ai_analysis_results(analysis_result, valid_rolls, invalid_rolls):
    """Format the AI analysis results for display"""
    if not analysis_result:
        return "❌ Failed to analyze attendance sheet"
    
    confidence_emoji = "🟢" if analysis_result.confidence_score >= 0.8 else "🟡" if analysis_result.confidence_score >= 0.6 else "🔴"
    
    result_text = f"""
    **🤖 AI Analysis Complete**
    
    **Confidence:** {confidence_emoji} {analysis_result.confidence_score:.1%}
    
    **Analysis Notes:** {analysis_result.notes}
    
    **Detected Roll Numbers:** {len(analysis_result.detected_roll_numbers)} found
    """
    
    if valid_rolls:
        result_text += f"\n**✅ Valid Students ({len(valid_rolls)}):** {', '.join(map(str, valid_rolls))}"
    
    if invalid_rolls:
        result_text += f"\n**⚠️ Unrecognized Roll Numbers ({len(invalid_rolls)}):** {', '.join(map(str, invalid_rolls))}"
    
    return result_text

def get_processing_status_message():
    """Return a status message for AI processing"""
    return """
    🔍 **AI Processing Status:**
    - Analyzing image content...
    - Detecting text and handwriting...
    - Identifying roll numbers...
    - Validating against student database...
    """