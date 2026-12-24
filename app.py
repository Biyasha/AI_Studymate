import streamlit as st 
import pymupdf

st.set_page_config(
    page_title = "AI Studymate",
    page_icon = "📚",
    layout = "wide"
)

if "extracted_pages" not in st.session_state:
    st.session_state.extracted_pages = []

if "document_processed" not in st.session_state:
    st.session_state.document_processed = False

if "document_name" not in st.session_state:
    st.session_state.document_name = ""


st.title("AI Studymate")
st.write("Your personal document learning companion.")
with st.sidebar:

    st.title("Document Upload")
    st.write("Upload your study material")
    uploaded_file = st.file_uploader(
        "Upload your study material (PDF format only)", 
        type=["pdf"]
    )

    if uploaded_file is not None:
        st.info(f"Selected: {uploaded_file.name}")

        if st.button("Process Document", use_container_width=True):
            try:
                with st.spinner("Processing your study material..."):

                    extracted_pages = []

                    with pymupdf.open(
                        stream=uploaded_file.getvalue(),
                        filetype = "pdf"
                    )as pdf_document:

                        total_pages = len(pdf_document)


                        for page_number, page in enumerate(pdf_document, start = 1):
                            page_text = page.get_text()

                            extracted_pages.append({
                                "page_number": page_number,
                                "text": page_text
                            })
                    st.session_state.extracted_pages = extracted_pages
                    st.session_state.document_name = uploaded_file.name 
                    st.session_state.document_processed = True
            
                st.success("Your document has been processed successfully!")

            except Exception as e:
                st.error(f"Processing failed: {str(e)}")
    

        st.divider()
        st.subheader("Document Satus")

        if st.session_state.document_processed:
            st.success("Document Ready for Study")
            st.write(f" {st.session_state.document_name} .")
            st.write(f"Total pages: {len(st.session_state.extracted_pages)}")
        else:
            st.warning("No document processed yet.")

st.info("Upload and process a pdf using the sidebar to get started.")        
