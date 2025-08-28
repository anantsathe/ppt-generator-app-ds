import re
from typing import List, Dict

def split_text_into_slides(text: str, guidance: str = "") -> List[Dict]:
    """
    Split text into logical slides based on content structure and optional guidance
    """
    slides = []
    
    # Check if text is markdown
    if is_markdown(text):
        slides = process_markdown_text(text, guidance)
    else:
        slides = process_plain_text(text, guidance)
    
    # Ensure we have at least one slide
    if not slides:
        slides = [{
            "title": "Presentation",
            "content": text[:500] + "..." if len(text) > 500 else text,
            "slide_type": "title_and_content"
        }]
    
    return slides

def is_markdown(text: str) -> bool:
    """Check if text contains markdown formatting"""
    markdown_patterns = [
        r'^#+ ',  # Headers
        r'\[.*\]\(.*\)',  # Links
        r'\*\*.*\*\*',  # Bold
        r'\*.*\*',  # Italic
        r'^- ',  # List items
        r'^\d+\.',  # Numbered lists
    ]
    
    for pattern in markdown_patterns:
        if re.search(pattern, text, re.MULTILINE):
            return True
    
    return False

def process_markdown_text(text: str, guidance: str) -> List[Dict]:
    """Process markdown text into slides"""
    slides = []
    lines = text.split('\n')
    
    current_slide = {"title": "", "content": "", "slide_type": "title_and_content"}
    content_buffer = []
    
    for line in lines:
        # Check for headers which might indicate new slides
        if re.match(r'^# ', line):  # H1 - likely a title slide
            if current_slide["content"] or current_slide["title"]:
                current_slide["content"] = '\n'.join(content_buffer)
                slides.append(current_slide)
                content_buffer = []
            
            current_slide = {
                "title": line.replace('# ', '').strip(),
                "content": "",
                "slide_type": "title" if not slides else "section_header"
            }
        
        elif re.match(r'^## ', line):  # H2 - likely a section header
            if current_slide["content"] or current_slide["title"]:
                current_slide["content"] = '\n'.join(content_buffer)
                slides.append(current_slide)
                content_buffer = []
            
            current_slide = {
                "title": line.replace('## ', '').strip(),
                "content": "",
                "slide_type": "section_header"
            }
        
        elif re.match(r'^### ', line):  # H3 - likely a slide title
            if current_slide["content"] or current_slide["title"]:
                current_slide["content"] = '\n'.join(content_buffer)
                slides.append(current_slide)
                content_buffer = []
            
            current_slide = {
                "title": line.replace('### ', '').strip(),
                "content": "",
                "slide_type": "title_and_content"
            }
        
        else:
            # Add content to buffer
            if line.strip():
                content_buffer.append(line)
    
    # Add the last slide
    if current_slide["title"] or content_buffer:
        current_slide["content"] = '\n'.join(content_buffer)
        slides.append(current_slide)
    
    return slides

def process_plain_text(text: str, guidance: str) -> List[Dict]:
    """Process plain text into slides using semantic segmentation"""
    # Clean up text by removing excessive whitespace
    text = re.sub(r'\n\s*\n', '\n\n', text.strip())
    
    # Split into paragraphs
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
    
    # If we have few paragraphs, just create one slide per paragraph
    if len(paragraphs) <= 5:
        slides = []
        for i, para in enumerate(paragraphs):
            slide_type = "title" if i == 0 else "title_and_content"
            title = "Introduction" if i == 0 else f"Point {i}"
            
            if len(para) > 200:
                # Split long paragraphs into multiple slides
                sentences = re.split(r'(?<=[.!?])\s+', para)
                current_content = []
                char_count = 0
                
                for sentence in sentences:
                    if char_count + len(sentence) > 500 and current_content:
                        slides.append({
                            "title": title,
                            "content": ' '.join(current_content),
                            "slide_type": slide_type
                        })
                        current_content = [sentence]
                        char_count = len(sentence)
                        title = f"Point {i} (cont.)"
                    else:
                        current_content.append(sentence)
                        char_count += len(sentence) + 1
                
                if current_content:
                    slides.append({
                        "title": title,
                        "content": ' '.join(current_content),
                        "slide_type": slide_type
                    })
            else:
                slides.append({
                    "title": title,
                    "content": para,
                    "slide_type": slide_type
                })
        
        return slides
    
    # For longer texts, use a more sophisticated approach
    slides = []
    current_slide = {"title": "Introduction", "content": "", "slide_type": "title_and_content"}
    char_count = 0
    max_chars_per_slide = 800
    
    for i, para in enumerate(paragraphs):
        # First paragraph is often a title/intro
        if i == 0 and len(para) < 100:
            current_slide["title"] = para
            continue
        
        # Check if adding this paragraph would exceed slide limits
        if char_count + len(para) > max_chars_per_slide and current_slide["content"]:
            slides.append(current_slide)
            
            # Start new slide
            current_slide = {
                "title": f"Section {len(slides) + 1}",
                "content": para,
                "slide_type": "title_and_content"
            }
            char_count = len(para)
        else:
            # Add paragraph to current slide
            if current_slide["content"]:
                current_slide["content"] += "\n\n" + para
            else:
                current_slide["content"] = para
            char_count += len(para)
    
    # Add the last slide
    if current_slide["content"]:
        slides.append(current_slide)
    
    # If we have guidance, adjust slide types accordingly
    if guidance:
        slides = apply_guidance_to_slides(slides, guidance)
    
    return slides

def apply_guidance_to_slides(slides: List[Dict], guidance: str) -> List[Dict]:
    """Apply guidance to adjust slide types and structure"""
    guidance_lower = guidance.lower()
    
    # Investor pitch deck structure
    if any(word in guidance_lower for word in ["investor", "pitch", "startup"]):
        if len(slides) > 0:
            slides[0]["slide_type"] = "title"  # Title slide
        
        # Try to map common pitch deck sections
        pitch_structure = [
            "problem", "solution", "market", "product", 
            "traction", "team", "business model", "competition",
            "funding", "ask"
        ]
        
        for i, slide in enumerate(slides[1:], 1):  # Skip title slide
            if i-1 < len(pitch_structure):
                slide["title"] = pitch_structure[i-1].title()
    
    # Technical presentation
    elif any(word in guidance_lower for word in ["technical", "research", "data"]):
        tech_structure = [
            "Introduction", "Methodology", "Results", 
            "Discussion", "Conclusion"
        ]
        
        for i, slide in enumerate(slides):
            if i < len(tech_structure):
                slide["title"] = tech_structure[i]
                if i == 0:
                    slide["slide_type"] = "title"
                elif i == len(slides)-1:
                    slide["slide_type"] = "section_header"
    
    return slides