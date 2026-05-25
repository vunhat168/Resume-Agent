import streamlit as st
import streamlit.components.v1 as components
import os
import base64
from src.workflow import SearchWorkflow
from src.database import VectorDBManager
from src.agents import ExtractionAgent 
from src.config import config
from langchain_core.documents import Document
import time

st.set_page_config(page_title="AI Recruitment Assistant", layout="wide")

@st.cache_resource
def get_services():
    return {
        "workflow": SearchWorkflow().build_graph(),
        "db_manager": VectorDBManager(),
        "extractor": ExtractionAgent(api_key=config.GOOGLE_API_KEY)
    }

services = get_services()

def render_upload_section():
    st.header("📄 CV Processor")
    
    selected_domain = st.selectbox("Select Domain", ["IT", "BANKING"], key="domain_selector")
    uploaded_file = st.file_uploader("Upload Resume (PDF)", type="pdf", key="cv_uploader")

    if uploaded_file is not None:
        if not os.path.exists("data"):
            os.makedirs("data")

        temp_path = os.path.join("data", uploaded_file.name)
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        if "temp_cv_data" not in st.session_state:
            if st.button("Extract Information", key="extract_btn"):
                with st.spinner("Analyzing CV..."):
                    try:
                        raw_data = services["extractor"].extract(temp_path, selected_domain)
                        st.session_state.temp_cv_data = raw_data
                        st.session_state.temp_cv_path = temp_path
                        st.rerun()
                    except Exception as e:
                        st.error(f"Extraction failed: {e}")

    if "temp_cv_data" in st.session_state:
        data = st.session_state.temp_cv_data
        st.subheader("Extracted Data")
        st.json(data)

        button_placeholder = st.empty()

        with button_placeholder.container():
            col1, col2 = st.columns(2)
            btn_add = col1.button("✅ Add to VectorDB", type="primary", key="add_to_db_final")
            btn_discard = col2.button("❌ Discard", key="discard_btn_final")

        if btn_add:
            button_placeholder.empty()

            with st.spinner("Uploading to Qdrant..."):
                try:
                    common_metadata = {
                        "full_name": getattr(data, 'full_name', 'Unknown'), 
                        "current_role": data.current_role,
                        "domain": data.domain,
                        "experience_years": data.experience_years,
                        "source_file": st.session_state.temp_cv_path,
                        "technical_skills": data.technical_skills_summary, 
                        "additional_skills": data.additional_skills_summary 
                    }

                    tech_doc = Document(
                        page_content=data.technical_skills_summary,
                        metadata=common_metadata
                    )

                    attr_doc = Document(
                        page_content=data.additional_skills_summary,
                        metadata=common_metadata
                    )

                    services["db_manager"].upload_documents(
                        collection_name=config.TECHNICAL_SKILL_COLLECTION_NAME,
                        documents=[tech_doc]
                    )

                    services["db_manager"].upload_documents(
                        collection_name=config.ADDITIONAL_SKILL_COLLECTION_NAME,
                        documents=[attr_doc]
                    )

                    st.success("Successfully added to VectorDB!")
                    
                    del st.session_state.temp_cv_data
                    
                    time.sleep(1.5)
                    st.rerun()

                except Exception as e:
                    st.error(f"Upload failed: {e}")

        if btn_discard:
            button_placeholder.empty()
            if os.path.exists(st.session_state.temp_cv_path):
                os.remove(st.session_state.temp_cv_path)
            
            if "temp_cv_data" in st.session_state:
                del st.session_state.temp_cv_data
            
            st.info("Discarded successfully.")
            time.sleep(1)
            st.rerun()

def display_pdf(file_path):
    with open(file_path, "rb") as f:
        base64_pdf = base64.b64encode(f.read()).decode('utf-8')
    pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="100%" height="600" type="application/pdf"></iframe>'
    st.markdown(pdf_display, unsafe_allow_html=True)

def render_search_section():
    st.header("🔍 Intelligent Candidate Search")
    query = st.text_input("Enter your requirements (e.g., Senior Java Dev in Banking)")

    if query:
        with st.spinner("Searching..."):
            result = services["workflow"].invoke({"query": query})
            docs = result.get("documents", [])

            if not docs:
                st.warning("No candidates found.")
                return

            for i, doc in enumerate(docs):
                with st.expander(f"📌 {doc.metadata.get('full_name', 'Unknown Candidate')} - {doc.metadata.get('current_role', 'N/A')}"):
                    col1, col2 = st.columns([1, 1])
                    with col1:
                        st.write(f"**Experience:** {doc.metadata.get('experience_years')} years")
                        st.write(f"**Technical skills:** {doc.metadata.get('technical_skills')}")
                        st.write(f"**Additional skills:** {doc.metadata.get('additional_skills')}")
                        st.write(f"**Domain:** {doc.metadata.get('domain')}")
                    
                    with col2:
                        file_path = doc.metadata.get('source_file')
                        if st.button(f"👁️ View PDF Resume", key=f"view_{i}"):
                            st.session_state.view_pdf = file_path

    if "view_pdf" in st.session_state:
        st.markdown('<div id="pdf-viewer-anchor"></div>', unsafe_allow_html=True)
        st.divider()
        st.subheader(f"Viewing: {os.path.basename(st.session_state.view_pdf)}")
        if st.button("Close Viewer"):
            del st.session_state.view_pdf
            if "should_scroll" in st.session_state:
                del st.session_state.should_scroll
            st.rerun()
        else:
            display_pdf(os.path.join(config.BASE_DIR, 'data', st.session_state.view_pdf))
            if st.session_state.get("should_scroll", False):
                components.html(
                    """
                    <script>
                        var element = window.parent.document.getElementById("pdf-viewer-anchor");
                        if (element) {
                            element.scrollIntoView({behavior: "smooth"});
                        }
                    </script>
                    """,
                    height=0,
                )
                st.session_state.should_scroll = False

def main():
    st.sidebar.title("HR Tech Dashboard")
    menu = ["Search Candidates", "Upload & Process CV"]
    choice = st.sidebar.selectbox("Navigation", menu)

    if choice == "Upload & Process CV":
        render_upload_section()
    else:
        render_search_section()

if __name__ == "__main__":
    main()