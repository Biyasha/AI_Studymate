import streamlit as st 
import pymupdf

st.set_page_config(
    page_title = "AI Studymate",
    page_icon = "📚"
)

st.title("AI Studymate")
st.write("Your personal document learning companion.")

uploaded_file = st.file_uploader(
    "Upload a PDF file", type=["pdf"]
)

if uploaded_file is not None:
    st.success(f"Uploaded: {uploaded_file.name}")

    with pymupdf.open(
        stream=uploaded_file.getvalue(),
        filetype = "pdf"
    )as pdf_document:

        st.write(f"Total pages: {len(pdf_document)}")


        for page_number, page in enumerate(pdf_document, start = 1):
            page_text = page.get_text()

            st.subheader(f"Page {page_number}")

            if page_text.strip():
                st.text_area(
                    f"Extracted text - Page {page_number}",
                    page_text,
                    height = 200
                )
            else:
                st.warning(
                    f"No selected text found on page{page_number}."
                )

