import os
import sys
from datetime import date
import streamlit as st

# Ensure the project root is on sys.path so that `travel_planner_project`
# can be imported as a package regardless of how Streamlit is invoked.
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

# Load .env BEFORE importing agent so GOOGLE_API_KEY is set in os.environ.
from dotenv import load_dotenv
load_dotenv(os.path.join(_ROOT, ".env"), override=True)

from travel_planner_project.agent import init_agent, plan_trip, ingest_documents

st.set_page_config(
    page_title="Wanderlust AI Planner",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium Custom CSS - Sleek Dark Mode with Neon Accents
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');

    /* Main Typography */
    .stApp {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Hero Section (Neon Cyber vibe) */
    .hero {
        padding: 4rem 0;
        text-align: center;
        background: linear-gradient(180deg, #0a0a0f 0%, #14141e 100%);
        border: 1px solid rgba(0, 243, 255, 0.2);
        border-radius: 20px;
        margin-bottom: 2rem;
        box-shadow: 0 0 30px rgba(0, 243, 255, 0.1), inset 0 0 20px rgba(188, 19, 254, 0.05);
        position: relative;
        overflow: hidden;
    }
    /* Subtle glowing grid background effect */
    .hero::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0; bottom: 0;
        background-image: 
            linear-gradient(rgba(0, 243, 255, 0.03) 1px, transparent 1px),
            linear-gradient(90deg, rgba(0, 243, 255, 0.03) 1px, transparent 1px);
        background-size: 30px 30px;
        pointer-events: none;
    }
    
    .hero h1 {
        font-size: 3.5rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
        background: linear-gradient(90deg, #00f3ff, #bc13fe);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 0 0 40px rgba(0, 243, 255, 0.3);
    }
    .hero p {
        font-size: 1.2rem;
        color: #94a3b8;
        font-weight: 300;
        letter-spacing: 1px;
    }
    
    /* Input Container Borders / Glassmorphism */
    div[data-testid="stVerticalBlockBorderWrapper"] > div {
        background: rgba(20, 20, 30, 0.6);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
    }
    
    /* Inputs */
    .stTextInput input, .stDateInput input, .stNumberInput input, .stTextArea textarea {
        background-color: rgba(0, 0, 0, 0.2) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        color: #e2e8f0 !important;
        transition: border-color 0.3s ease, box-shadow 0.3s ease;
    }
    .stTextInput input:focus, .stDateInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus {
        border-color: #00f3ff !important;
        box-shadow: 0 0 10px rgba(0, 243, 255, 0.2) !important;
    }
    
    /* Neon Generate Button */
    .stButton>button {
        width: 100%;
        background: transparent;
        color: #00f3ff;
        border: 2px solid #00f3ff;
        padding: 0.75rem 1.5rem;
        border-radius: 12px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 2px;
        transition: all 0.3s ease;
        box-shadow: 0 0 15px rgba(0, 243, 255, 0.2);
    }
    .stButton>button:hover {
        background: #00f3ff;
        color: #000000 !important;
        box-shadow: 0 0 30px rgba(0, 243, 255, 0.6);
        transform: translateY(-2px);
    }
    
    /* Upload Button secondary styling */
    div[data-testid="stVerticalBlock"] div[data-testid="stButton"] button {
        border-color: #bc13fe;
        color: #bc13fe;
        box-shadow: 0 0 15px rgba(188, 19, 254, 0.2);
    }
    div[data-testid="stVerticalBlock"] div[data-testid="stButton"] button:hover {
        background: #bc13fe;
        color: white !important;
        box-shadow: 0 0 30px rgba(188, 19, 254, 0.6);
    }
    
    /* Primary action button targeting */
    button[kind="primary"] {
        background: linear-gradient(90deg, #00f3ff, #bc13fe) !important;
        color: white !important;
        border: none !important;
        box-shadow: 0 0 20px rgba(188, 19, 254, 0.4) !important;
    }
    button[kind="primary"]:hover {
        box-shadow: 0 0 40px rgba(0, 243, 255, 0.6) !important;
    }
    
    /* Generated Itinerary Content */
    .itinerary-container {
        background: rgba(15, 15, 25, 0.8);
        padding: 2.5rem;
        border-radius: 16px;
        border: 1px solid rgba(0, 243, 255, 0.15);
        font-size: 1.15rem;
        line-height: 1.8;
        color: #cbd5e1;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.5), inset 0 0 20px rgba(255, 255, 255, 0.02);
    }
    .itinerary-container h1, .itinerary-container h2, .itinerary-container h3 {
        color: #00f3ff;
    }
    .itinerary-container strong {
        color: #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)

# Hero Header
st.markdown("""
<div class="hero">
    <h1>✈️ Wanderlust AI</h1>
    <p>Your intelligent, context-aware personal travel concierge</p>
</div>
""", unsafe_allow_html=True)

# Main Application Layout
col1, col2 = st.columns([1, 2.5], gap="large")

with col1:
    st.markdown("### 🎯 Trip Configuration", help="Tell us about your dream trip")
    
    with st.container(border=True):
        destination = st.text_input("🌍 Destination", placeholder="e.g., Kyoto, Japan")
        
        c1, c2 = st.columns(2)
        with c1:
            start_date = st.date_input("📅 Start Date", value=date.today())
        with c2:
            end_date = st.date_input("🏁 End Date", value=date.today())
            
        budget = st.number_input("💰 Budget ($)", min_value=0.0, value=2500.0, step=100.0)
        prefs = st.text_area("✨ Preferences", placeholder="e.g., Foodie, relaxed pace, hiking...", height=100)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 📚 Context Documents", help="Upload flight tickets, saved blogs, or inspiration PDFs")
    
    with st.container(border=True):
        uploaded_files = st.file_uploader("Upload reference files", accept_multiple_files=True, type=["pdf", "txt"], label_visibility="collapsed")
        if st.button("📤 Ingest Documents"):
            if not uploaded_files:
                st.warning("Please upload files first.")
            else:
                paths = []
                for f in uploaded_files:
                    tmp = os.path.join("./.tmp", f.name)
                    os.makedirs(os.path.dirname(tmp), exist_ok=True)
                    with open(tmp, "wb") as out:
                        out.write(f.getbuffer())
                    paths.append(tmp)
                if paths:
                    with st.spinner("Processing documents..."):
                        ingest_documents(paths)
                        st.success("✅ Context ingested into agent memory!")

with col2:
    st.markdown("### 🗺️ Your Personalized Itinerary")
    
    # Initialize session state for the generated plan so it survives re-runs
    if "plan_result" not in st.session_state:
        st.session_state.plan_result = None

    # Empty state placeholder
    placeholder = st.empty()
    
    if st.button("✨ Generate My Travel Plan ✨", use_container_width=True, type="primary"):
        if not destination:
            st.error("⚠️ Please specify a destination first!")
        else:
            with st.spinner("🧠 AI is crafting your perfect journey..."):
                init_agent()  
                result = plan_trip(destination, str(start_date), str(end_date), budget, prefs)
                st.session_state.plan_result = result
            st.balloons()
            
    if st.session_state.plan_result:
        # Render result beautifully
        st.markdown(f'<div class="itinerary-container">{st.session_state.plan_result}</div>', unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # PDF Generation
        try:
            from fpdf import FPDF
            
            def create_pdf(text):
                pdf = FPDF()
                pdf.add_page()
                pdf.set_auto_page_break(auto=True, margin=15)
                pdf.set_font("helvetica", size=12)
                # Fallback non-latin1 characters (like emojis) to avoid font errors
                safe_text = text.encode('latin-1', 'replace').decode('latin-1')
                pdf.multi_cell(0, 7, safe_text)
                return bytes(pdf.output())
                
            pdf_bytes = create_pdf(st.session_state.plan_result)
            
            st.download_button(
                label="📥 Download Plan as PDF",
                data=pdf_bytes,
                file_name=f"{destination.replace(' ', '_')}_Itinerary.pdf",
                mime="application/pdf",
                type="primary"
            )
        except Exception as e:
            st.error(f"Could not generate PDF: {e}")
            
    else:
        placeholder.info("👈 Fill out the configuration on the left and click **Generate** to create your trip!")
