import os
import tempfile
import streamlit as st
from utils import process_pptx_template, create_presentation, split_text_into_slides, generate_slide_content
import io
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set default port for Hugging Face
if os.environ.get('SPACE_ID') is not None:
    # We're running on Hugging Face Spaces
    os.environ['STREAMLIT_SERVER_PORT'] = '7860'
    os.environ['STREAMLIT_SERVER_ADDRESS'] = '0.0.0.0'

# Set page configuration
st.set_page_config(
    page_title="PPT Generator",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f4e79;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #2e75b6;
        margin-bottom: 1rem;
    }
    .info-text {
        background-color: #e6f2ff;
        padding: 15px;
        border-radius: 5px;
        margin-bottom: 15px;
    }
    .uploaded-file {
        background-color: #f0f7ff;
        padding: 10px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .debug-info {
        font-family: monospace;
        background-color: #f5f5f5;
        padding: 10px;
        border-radius: 5px;
        font-size: 0.8rem;
        margin: 10px 0;
        max-height: 200px;
        overflow-y: auto;
    }
</style>
""", unsafe_allow_html=True)

def main():
    st.markdown('<h1 class="main-header">Your Text, Your Style – Auto-Generate a Presentation</h1>', unsafe_allow_html=True)
    
    # Initialize session state variables
    if 'api_provider' not in st.session_state:
        st.session_state.api_provider = "Anthropic"
    if 'generated_pptx' not in st.session_state:
        st.session_state.generated_pptx = None
    if 'template_analysis' not in st.session_state:
        st.session_state.template_analysis = None
    if 'debug_info' not in st.session_state:
        st.session_state.debug_info = ""
    
    # Sidebar for inputs
    with st.sidebar:
        st.markdown('<div class="sub-header">Configuration</div>', unsafe_allow_html=True)
        
        # API provider selection
        api_provider = st.selectbox(
            "Choose LLM API Provider",
            options=["Anthropic", "OpenAI", "Gemini"],
            index=0,
            key="api_provider_select"
        )
        st.session_state.api_provider = api_provider
        
        # API key input
        api_key = st.text_input(
            f"{api_provider} API Key",
            type="password",
            help="Your API key is not stored and is only used for this session."
        )
        
        # Template file upload
        st.markdown('<div class="sub-header">Template</div>', unsafe_allow_html=True)
        template_file = st.file_uploader(
            "Upload PowerPoint Template (.pptx or .potx)",
            type=["pptx", "potx"],
            help="Upload a PowerPoint template to apply its style to your presentation"
        )
        
        if template_file:
            st.markdown(f'<div class="uploaded-file">Uploaded: {template_file.name}</div>', unsafe_allow_html=True)
            # Analyze template
            if st.button("Analyze Template"):
                with st.spinner("Analyzing template..."):
                    try:
                        st.session_state.template_analysis = process_pptx_template(template_file)
                        st.success("Template analyzed successfully!")
                        st.json(st.session_state.template_analysis)
                    except Exception as e:
                        st.error(f"Error analyzing template: {str(e)}")
        
        # Debug toggle
        debug_mode = st.checkbox("Debug Mode", value=False)
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown('<div class="sub-header">Your Content</div>', unsafe_allow_html=True)
        
        # Text input
        input_text = st.text_area(
            "Paste your text here (markdown or prose)",
            height=300,
            placeholder="Paste your content here. This could be markdown, long-form prose, or any text you want to turn into a presentation."
        )
        
        # Optional guidance
        guidance = st.text_input(
            "Optional guidance (tone, structure, use case)",
            placeholder="e.g., 'turn into an investor pitch deck', 'make it technical', 'professional tone'"
        )
        
        # Generate button
        if st.button("Generate Presentation", type="primary", use_container_width=True):
            if not input_text:
                st.error("Please provide some text to convert into a presentation.")
            else:
                # Use a default template if none provided
                if not template_file:
                    st.warning("No template uploaded. Using default styling.")
                    default_template_path = os.path.join("templates", "default_template.pptx")
                    if os.path.exists(default_template_path):
                        template_file = open(default_template_path, "rb")
                    else:
                        # Create a simple default template in memory
                        template_file = None
            
            # Process the input
            with st.spinner("Generating your presentation..."):
                try:
                    # Split text into slides
                    slides_structure = split_text_into_slides(input_text, guidance)
                    
                    # Debug info
                    debug_text = f"Input text length: {len(input_text)} characters\n"
                    debug_text += f"Generated {len(slides_structure)} slides\n"
                    debug_text += f"Slide structure: {slides_structure}\n"
                    st.session_state.debug_info = debug_text
                    
                    # Generate slide content using LLM (only if API key is provided)
                    if api_key:
                        slides_content = generate_slide_content(
                            slides_structure, 
                            guidance, 
                            api_provider, 
                            api_key
                        )
                    else:
                        # Use the structure without LLM enhancement
                        slides_content = slides_structure
                        st.warning("No API key provided. Using basic formatting without AI enhancement.")
                    
                    # Create presentation
                    pptx_bytes = create_presentation(
                        slides_content, 
                        template_file, 
                        st.session_state.template_analysis if st.session_state.template_analysis else {}
                    )
                    
                    # Store in session state
                    st.session_state.generated_pptx = pptx_bytes
                    st.success(f"Presentation generated successfully with {len(slides_content)} slides!")
                    
                except Exception as e:
                    st.error(f"Error generating presentation: {str(e)}")
                    st.session_state.debug_info += f"Error: {str(e)}"
    
    with col2:
        st.markdown('<div class="sub-header">Preview & Download</div>', unsafe_allow_html=True)
        
        if st.session_state.generated_pptx:
            # Download button
            st.download_button(
                label="Download Presentation",
                data=st.session_state.generated_pptx,
                file_name="generated_presentation.pptx",
                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                use_container_width=True
            )
            
            # Show slide count
            st.info(f"Your presentation with {len(slides_content) if 'slides_content' in locals() else 'multiple'} slides is ready for download!")
            
            # Simple slide preview
            st.markdown("**Slide Preview**")
            # Store slides_content in session state to access it later
            if 'slides_content' in locals():
                st.session_state.slides_content = slides_content
                
            if hasattr(st.session_state, 'slides_content'):
                for i, slide in enumerate(st.session_state.slides_content):
                    with st.expander(f"Slide {i+1}: {slide.get('title', 'No title')}"):
                        content = slide.get('content', 'No content')
                        if isinstance(content, list):
                            # Convert list to string with bullet points
                            content = "\n".join([f"• {item}" for item in content])
                        st.write(content[:200] + "..." if len(content) > 200 else content)
        
        # Debug information
        if debug_mode and st.session_state.debug_info:
            st.markdown("**Debug Information**")
            st.markdown(f'<div class="debug-info">{st.session_state.debug_info}</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()