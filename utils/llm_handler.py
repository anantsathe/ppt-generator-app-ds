import os
import requests
import json
import re
from typing import List, Dict

def generate_slide_content(slides_structure: List[Dict], guidance: str, api_provider: str, api_key: str) -> List[Dict]:
    """
    Use LLM to enhance slide content based on structure and guidance
    """
    if not api_key:
        # If no API key provided, return the original structure without enhancement
        return slides_structure
    
    if api_provider == "Anthropic":
        return generate_with_anthropic(slides_structure, guidance, api_key)
    elif api_provider == "OpenAI":
        return generate_with_openai(slides_structure, guidance, api_key)
    elif api_provider == "Gemini":
        return generate_with_gemini(slides_structure, guidance, api_key)
    else:
        # Default to returning the original structure without enhancement
        return slides_structure

def generate_with_anthropic(slides_structure: List[Dict], guidance: str, api_key: str) -> List[Dict]:
    """Generate slide content using Anthropic's API"""
    enhanced_slides = []
    
    for i, slide in enumerate(slides_structure):
        # Prepare the prompt for Claude
        prompt = f"""
        You are a presentation design assistant. Based on the following slide information and optional guidance, 
        enhance the slide content to be more suitable for a presentation.
        
        Slide {i+1} of {len(slides_structure)}:
        Title: {slide.get('title', 'No title')}
        Content: {slide.get('content', 'No content')}
        Slide Type: {slide.get('slide_type', 'title_and_content')}
        
        Optional Guidance: {guidance or 'None provided'}
        
        Please return enhanced content for this slide in JSON format with:
        - title: improved title (string)
        - content: improved content (string, concise, bullet points if appropriate)
        - notes: speaker notes for this slide (string)
        - slide_type: appropriate slide type (string)
        
        Keep the content concise and suitable for a presentation slide.
        Return ONLY valid JSON, no other text.
        """
        
        # Make API call to Anthropic
        headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }
        
        data = {
            "model": "claude-3-5-sonnet-20241022",
            "max_tokens": 1000,
            "messages": [{"role": "user", "content": prompt}]
        }
        
        try:
            response = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result["content"][0]["text"]
                
                # Extract JSON from response
                try:
                    # Claude might wrap the JSON in ```json ``` blocks
                    if "```json" in content:
                        json_str = content.split("```json")[1].split("```")[0].strip()
                    elif "```" in content:
                        json_str = content.split("```")[1].split("```")[0].strip()
                    else:
                        json_str = content
                    
                    enhanced_slide = json.loads(json_str)
                    
                    # Ensure all values are strings, not lists
                    enhanced_slide = ensure_string_values(enhanced_slide)
                    
                    enhanced_slides.append(enhanced_slide)
                except (json.JSONDecodeError, KeyError) as e:
                    print(f"JSON parsing error: {e}")
                    # Fallback: use original slide if JSON parsing fails
                    enhanced_slides.append(slide)
            else:
                print(f"API error: {response.status_code} - {response.text}")
                # Fallback: use original slide if API call fails
                enhanced_slides.append(slide)
        
        except Exception as e:
            print(f"Error calling Anthropic API: {e}")
            enhanced_slides.append(slide)
    
    return enhanced_slides

def ensure_string_values(slide_data: Dict) -> Dict:
    """Ensure all values in the slide data are strings, not lists"""
    result = {}
    
    for key, value in slide_data.items():
        if isinstance(value, list):
            # Convert list to string with bullet points
            if all(isinstance(item, str) for item in value):
                result[key] = "\n• ".join([""] + value) if value else ""
            else:
                result[key] = str(value)
        else:
            result[key] = str(value) if value is not None else ""
    
    # Ensure all required keys are present
    for key in ["title", "content", "notes", "slide_type"]:
        if key not in result:
            result[key] = ""
    
    return result

def generate_with_openai(slides_structure: List[Dict], guidance: str, api_key: str) -> List[Dict]:
    """Generate slide content using OpenAI's API"""
    # For now, return the original structure without enhancement
    # You can implement OpenAI API integration here if needed
    return slides_structure

def generate_with_gemini(slides_structure: List[Dict], guidance: str, api_key: str) -> List[Dict]:
    """Generate slide content using Gemini's API"""
    # For now, return the original structure without enhancement
    # You can implement Gemini API integration here if needed
    return slides_structure