import os
import asyncio
from PIL import Image as PILImage
from agno.agent import Agent
from agno.models.google import Gemini
import streamlit as st
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.media import Image as AgnoImage

st.set_page_config(layout="wide")

# 🔧 Ensure there's an event loop for async calls in Streamlit
try:
    asyncio.get_running_loop()
except RuntimeError:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)


if "GOOGLE_API_KEY" not in st.session_state:
    st.session_state.GOOGLE_API_KEY = None

with st.sidebar:
    st.title("ℹ️ Configuration")

    if not st.session_state.GOOGLE_API_KEY:
        api_key = st.text_input(
            "Enter your Google API Key:",
            type="password"
        )
        st.caption(
            "Get your API key from [Google AI Studio]"
            "(https://aistudio.google.com/apikey) 🔑"
        )
        if api_key:
            st.session_state.GOOGLE_API_KEY = api_key
            st.success("API Key saved!")
            st.rerun()
    else:
        st.success("API Key is configured")
        if st.button("🔄 Reset API Key"):
            st.session_state.GOOGLE_API_KEY = None
            st.rerun()

    st.info(
        "This tool provides AI-powered analysis of wound images using "
        "computer vision to assist healthcare professionals."
    )
    st.warning(
        "⚠ DISCLAIMER: This tool is for educational and informational purposes only "
        "and is **NOT** a substitute for professional medical advice, diagnosis, or "
        "treatment. All analyses should be reviewed by qualified healthcare professionals. "
        "Do not make medical decisions based solely on this analysis. Consult with a "
        "doctor or other qualified health provider regarding any medical condition or treatment."
    )

# --- Wound Assessment Agent Configuration ---
wound_agent = Agent(
    model=Gemini(
        # Consider gemini-1.5-pro or flash depending on desired capability/cost
        # Flash is faster and cheaper, Pro might be more accurate
        id="gemini-2.0-flash",
        api_key=st.session_state.GOOGLE_API_KEY
    ),
    tools=[DuckDuckGoTools()],
    markdown=True
) if st.session_state.GOOGLE_API_KEY else None

if not wound_agent:
    st.warning("Please configure your Google API key in the sidebar to continue")

# --- Wound Assessment Query ---
# --- Wound Assessment Query ---
query = """
You are a specialized Wound Care AI assistant trained to analyze wound images. Your goal is to provide a structured assessment based **only** on the visual information in the provided image and general wound care knowledge. **Do not diagnose medical conditions or provide treatment plans.** Structure your response according to the template below. If information cannot be determined from the image, state "Not assessable from image".

### 1. Wound Characteristics (Based on Image)
- **Location:** (e.g., Lower leg, abdomen, sacrum - state if unclear)
- **Wound Type (Visual Estimate):** (e.g., Appears consistent with pressure injury, surgical dehiscence, venous ulcer, burn, abrasion, laceration - state if unclear)
- **Dimensions (Estimate from image):**
    - Length (cm): [Estimate]
    - Width (cm): [Estimate]
    - Depth: [Estimate - e.g., Superficial, Partial Thickness, Full Thickness, Not assessable]
    - Undermining/Tunneling: [Present/Absent/Not assessable]
- **Wound Bed Tissue (% estimates):**
    - Granulation Tissue (%): [Estimate - pink/red, moist, bumpy]
    - Slough (%): [Estimate - yellow/tan, stringy, soft]
    - Eschar (%): [Estimate - black/brown, hard, dry]
    - Epithelial Tissue (%): [Estimate - pink/pearly, advancing edges]
    - Other visible structures (e.g., bone, tendon, implant): [Describe if visible]
- **Exudate (Visual Estimate):**
    - Amount: [None visible, Scant, Moderate, Large - based on dressing/wound bed moisture if visible]
    - Type: [Serous (clear), Sanguineous (bloody), Serosanguinous (pinkish), Purulent (pus-like) - based on color/consistency if visible, otherwise Not assessable]
- **Wound Edges:** [Well-defined, Irregular, Rolled (epibole), Macerated, Not clearly visible]

### 2. Periwound Skin Assessment (Based on Image)
- **Color:** [Normal for patient skin tone, Erythema (redness), Pallor (paleness), Cyanosis (bluish), Hyperpigmentation]
- **Integrity:** [Intact, Denuded (stripped), Macerated (soft/white from moisture), Dry/Scaly, Blistered, Rash]
- **Edema (Swelling):** [Present/Absent/Not assessable]
- **Signs Suggestive of Potential Infection (Visual Only):** [Note any significant localized erythema, purulent discharge, or malodor *if inferable* from image appearance - **State these are visual cues only and require clinical confirmation**]

### 3. Overall Impression (Based on Image)
- Summarize the key visual characteristics of the wound and periwound area.
- State if the visual appearance suggests potential complications (e.g., heavy bioburden, poor perfusion cues, maceration). **Avoid definitive statements.**

### 4. Patient-Friendly Explanation
- Explain the *visual findings* in simple terms a patient might understand.
- Focus on describing what is seen (e.g., "The image shows an open area on your [location]. Part of the wound bed looks pink and healthy, which is good for healing, while some areas have [yellow/black] tissue that might need to be cleaned away. The skin around the wound looks [describe color/texture].")
- **Reiterate that this visual assessment needs to be confirmed by their healthcare provider.**

### 5. General Information & Research Context
**(Use DuckDuckGo Search for the following points in this section):**
- Find **general information** relevant to the *estimated* wound type or observed characteristics (e.g., 'granulation tissue in wounds', 'management principles for venous ulcers', 'signs of wound infection').
- Provide 2-3 brief summaries of general information found (e.g., typical healing phases, importance of moisture balance, general types of dressings used for certain tissue types). **Present these summaries directly below, without repeating the section header.**
- Include links to reputable sources (e.g., medical organizations, educational sites) for general wound care information found during the search.
- **Crucially, conclude this section with the statement:** "Specific treatment recommendations must come from a qualified healthcare provider after a full clinical assessment."

Format your response using clear markdown headers and bullet points for all sections. Be concise yet thorough based *only* on the visual evidence and general knowledge. **DO NOT PROVIDE MEDICAL ADVICE OR DIAGNOSIS.**
"""

st.title("🩹 Wound Assessment Agent (Informational)")
st.write("Upload a wound image for AI-powered visual analysis.")
st.markdown("**Disclaimer:** This tool provides automated visual assessment for informational purposes ONLY. It is **NOT** a substitute for professional medical evaluation. Always consult a qualified healthcare provider.")

# Create containers for better organization
upload_container = st.container()
image_container = st.container()
analysis_container = st.container()

with upload_container:
    uploaded_file = st.file_uploader(
        "Upload Wound Image",
        type=["jpg", "jpeg", "png"], # Removed DICOM as less common for wounds
        help="Supported formats: JPG, JPEG, PNG. Ensure good lighting and focus."
    )

if uploaded_file is not None:
    with image_container:
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            try:
                image = PILImage.open(uploaded_file)
                # Basic check for image mode (convert if necessary, e.g., RGBA to RGB)
                if image.mode == 'RGBA':
                    image = image.convert('RGB')
                elif image.mode == 'P': # Handle palette mode
                     image = image.convert('RGB')

                width, height = image.size
                aspect_ratio = width / height
                # Adjust max display width if needed
                max_display_width = 600
                new_width = min(width, max_display_width)
                new_height = int(new_width / aspect_ratio)
                resized_image = image.resize((new_width, new_height))

                st.image(
                    resized_image,
                    caption="Uploaded Wound Image",
                    use_container_width=True
                )

                analyze_button = st.button(
                    "🔍 Analyze Wound Image",
                    type="primary",
                    use_container_width=True
                )
            except Exception as e:
                st.error(f"Error processing image: {e}")
                analyze_button = False # Disable button if image processing fails

    with analysis_container:
        if analyze_button and wound_agent: # Check if agent is initialized
            with st.spinner("🔄 Analyzing wound image... Please wait."):
                temp_path = None # Initialize temp_path
                try:
                    # Save the potentially converted image for Agno
                    temp_path = f"temp_wound_image_{os.path.basename(uploaded_file.name)}.png"
                    # Ensure the saved image is RGB
                    image_to_save = PILImage.open(uploaded_file)
                    if image_to_save.mode != 'RGB':
                        image_to_save = image_to_save.convert('RGB')
                    image_to_save.save(temp_path, format="PNG") # Save as PNG

                    # Create AgnoImage object
                    agno_image = AgnoImage(filepath=temp_path)

                    # Run analysis
                    response = wound_agent.run(query, images=[agno_image])

                    st.markdown("### 📋 Wound Assessment Results")
                    st.markdown("---")
                    st.markdown(response.content)
                    st.markdown("---")
                    st.warning( # Reinforce disclaimer after results
                        "**Reminder:** This AI analysis is based solely on the image and general knowledge. "
                        "It does **not** replace a clinical examination by a healthcare professional. "
                        "Consult your provider for diagnosis and treatment."
                    )
                except Exception as e:
                    st.error(f"Analysis failed: {e}")
                    st.error("Please ensure the uploaded image is valid and your API key is correct.")
                finally:
                    # Clean up the temporary file
                    if temp_path and os.path.exists(temp_path):
                        try:
                            os.remove(temp_path)
                        except OSError as e:
                            st.warning(f"Could not remove temporary file {temp_path}: {e}")
        elif analyze_button and not wound_agent:
             st.error("Agent not initialized. Please configure your API Key in the sidebar.")


elif not wound_agent and st.session_state.GOOGLE_API_KEY is None:
     st.info("🔐 Please enter your Google API Key in the sidebar to activate the agent.")
elif wound_agent:
     st.info("👆 Please upload a wound image to begin analysis.")