from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
import io
import json

def process_pptx_template(template_file):
    """
    Analyze a PowerPoint template to extract styles, layouts, and other design elements
    """
    # Read the file content if it's a file-like object
    if hasattr(template_file, 'read'):
        template_content = template_file.read()
        template_file = io.BytesIO(template_content)
    
    try:
        prs = Presentation(template_file)
    except:
        # If template processing fails, create a default presentation
        prs = Presentation()
    
    template_analysis = {
        "slide_layouts": [],
        "color_scheme": {},
        "font_styles": {},
        "master_slides": [],
        "images": []
    }
    
    # Analyze slide masters
    for master in prs.slide_masters:
        master_info = {
            "name": getattr(master, 'name', 'Unknown'),
            "background": analyze_background(master.background),
            "placeholders": []
        }
        
        # Analyze placeholders
        for placeholder in master.placeholders:
            placeholder_info = {
                "type": placeholder.placeholder_format.type,
                "width": placeholder.width,
                "height": placeholder.height,
                "left": placeholder.left,
                "top": placeholder.top
            }
            master_info["placeholders"].append(placeholder_info)
        
        template_analysis["master_slides"].append(master_info)
    
    # Analyze slide layouts
    for layout in prs.slide_layouts:
        layout_info = {
            "name": layout.name,
            "placeholders": []
        }
        
        for placeholder in layout.placeholders:
            placeholder_info = {
                "type": placeholder.placeholder_format.type,
                "width": placeholder.width,
                "height": placeholder.height,
                "left": placeholder.left,
                "top": placeholder.top
            }
            layout_info["placeholders"].append(placeholder_info)
        
        template_analysis["slide_layouts"].append(layout_info)
    
    # Extract images from template
    for i, slide in enumerate(prs.slides):
        for shape in slide.shapes:
            if hasattr(shape, 'image'):
                image_info = {
                    "slide_index": i,
                    "image_data": shape.image.blob,
                    "image_type": shape.image.content_type,
                    "width": shape.width,
                    "height": shape.height,
                    "left": shape.left,
                    "top": shape.top
                }
                template_analysis["images"].append(image_info)
    
    return template_analysis

def analyze_background(background):
    """Analyze the background of a slide"""
    if hasattr(background, 'fill') and background.fill.type == 1:  # Solid fill
        return {
            "type": "solid",
            "color": str(background.fill.fore_color.rgb) if background.fill.fore_color.rgb else "default"
        }
    elif hasattr(background, 'fill') and background.fill.type == 2:  # Gradient fill
        return {"type": "gradient"}
    elif hasattr(background, 'fill') and background.fill.type == 3:  # Picture fill
        return {"type": "picture"}
    else:
        return {"type": "unknown"}

def create_presentation(slides_content, template_file, template_analysis):
    """
    Create a presentation based on the content and template analysis
    """
    # Use the template file if provided, otherwise create a blank presentation
    if template_file:
        # Reset file pointer if it's a file-like object
        if hasattr(template_file, 'seek'):
            template_file.seek(0)
        try:
            prs = Presentation(template_file)
        except:
            prs = Presentation()
    else:
        prs = Presentation()
    
    # Clear existing slides if using a template with content
    if len(prs.slides) > 0:
        for i in range(len(prs.slides) - 1, -1, -1):
            rId = prs.slides._sldIdLst[i].rId
            prs.part.drop_rel(rId)
        prs.slides._sldIdLst.clear()
    
    # Create slides based on content
    for i, slide_data in enumerate(slides_content):
        # Choose layout based on slide type
        layout = choose_layout(prs, slide_data.get("slide_type", "title_and_content"), i)
        
        # Add slide
        slide = prs.slides.add_slide(layout)
        
        # Add title
        if "title" in slide_data and slide_data["title"]:
            title_shape = slide.shapes.title
            if title_shape:
                title_shape.text = slide_data["title"]
        
        # Add content
        if "content" in slide_data and slide_data["content"]:
            # Find content placeholder
            for shape in slide.placeholders:
                if (hasattr(shape, 'placeholder_format') and 
                    hasattr(shape.placeholder_format, 'type') and
                    shape.placeholder_format.type == 1 and 
                    shape != slide.shapes.title):  # Content placeholder
                    text_frame = shape.text_frame
                    text_frame.clear()  # Clear default text
                    
                    # Add content with formatting
                    p = text_frame.paragraphs[0]
                    run = p.add_run()
                    run.text = slide_data["content"]
                    if hasattr(p, 'font') and hasattr(p.font, 'size'):
                        p.font.size = Pt(18)
                    break
            else:
                # If no content placeholder found, add a text box
                left = Inches(1)
                top = Inches(1.5)
                width = Inches(8)
                height = Inches(5)
                text_box = slide.shapes.add_textbox(left, top, width, height)
                text_frame = text_box.text_frame
                text_frame.text = slide_data["content"]
        
        # Add speaker notes if available
        if "notes" in slide_data and slide_data["notes"]:
            notes_slide = slide.notes_slide
            text_frame = notes_slide.notes_text_frame
            text_frame.text = slide_data["notes"]
    
    # Save presentation to bytes
    pptx_bytes = io.BytesIO()
    prs.save(pptx_bytes)
    pptx_bytes.seek(0)
    
    return pptx_bytes.getvalue()

def choose_layout(prs, slide_type, slide_index):
    """Choose an appropriate layout based on slide type and position"""
    # Map slide types to layout indices
    layout_mapping = {
        "title": 0,  # Title slide
        "section_header": 1,  # Section header
        "title_and_content": 1,  # Title and content
        "two_content": 3,  # Two content
        "comparison": 4,  # Comparison
        "title_only": 5,  # Title only
        "blank": 6,  # Blank
        "content_with_caption": 7,  # Content with caption
        "picture_with_caption": 8,  # Picture with caption
    }
    
    # Use title layout for first slide if not specified
    if slide_index == 0 and slide_type != "section_header":
        slide_type = "title"
    
    # Get the layout index
    layout_idx = layout_mapping.get(slide_type, 1)  # Default to title and content
    
    # Ensure the layout index is within bounds
    if layout_idx >= len(prs.slide_layouts):
        layout_idx = 1  # Fallback to title and content
    
    return prs.slide_layouts[layout_idx]