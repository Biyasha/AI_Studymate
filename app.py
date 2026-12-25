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

if "summary_generated" not in st.session_state:
    st.session_state.summary_generated = False

if "quiz_score" not in st.session_state:
    st.session_state.quiz_score = 0

if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False



st.title("AI Studymate")
st.write("Your personal document learning companion.")

#pdf uploaad section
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

tab1, tab2, tab3, tab4 = st.tabs([
    "💬 Chat Q&A",
    "📝 Summary",
    "🧠 Quiz",
    "📊 Progress"
])

#chat section 
with tab1:
    st.header("💬 Chat Q&A")

    st.write("Ask questions about your uploaded study material.")

    if st.session_state.document_processed:
        user_question = st.text_input(
            "Enter your question here",
            placeholder="Type your question about the document..."
        )
        if st.button("Ask Question"):
            if user_question.strip():
                st.markdown("### Your Question")
                st.write(user_question)

                st.markdown("### Answer") 
                st.info(
                    "This is a placeholder answer. The actual answer will be generated based on the content of the uploaded document." \
                    "An OS is a software that manages computer hardware and software resources and provides common services for computer programs." \
                )

                st.markdown("### Source Reference")

                st.success("Source: Page 3")

            else:
                st.warning("Please enter a question.")
    else:
        st.warning("Please upload and process a document first to enable the Q&A feature.")


#summary section

with tab2:
    st.header("📝 Summary")
    st.write("Generate a quick summary of your uploaded study material.")

    if st.session_state.document_processed:

        st.success(f"Document loaded: {st.session_state.document_name}")
        if st.button("Generate Summary"):
            st.session_state.summary_generated = True 
        
        if st.session_state.get("summary_generated", False):
            st.subheader("Summary")

            st.markdown("""
            ### Introduction to Operating Systems

            An Operating System (OS) is system software
            that manages computer hardware and software resources.

            **Key points:**

            - Manages CPU, memory and other resources.
            - Provides an interface between users and hardware.
            - Manages files and directories.
            - Controls the execution of programs.
            - Provides security and access control.

            **Conclusion:**

            An Operating System acts as an intermediary
            between users and computer hardware.
            """)
    else:
        st.warning("Please upload and process a document first to enable the summary feature.")

#Quiz section

with tab3:
    st.header("🧠 Quiz")
    if st.session_state.document_processed:
        st.write("Test your knowledge with a quiz based on your uploaded study material.")

    
        st.success(f"Document loaded: {st.session_state.document_name}")

        st.subheader("Sample MCQ")

        st.subheader("1.What is OS?")

        q1 = st.radio(
            "Select your answer:",
            [
                "A. A software that manages computer hardware and software resources.",
                "B. A programming language.",
                "C. A type of computer hardware.",
                "D. None of the above."
            ],

            key = "quiz_q1"
        )

        st.divider()

        st.subheader("2.Which of the following is NOT a function of an OS?")

        q2 = st.radio(
            "Select your answer:",
            [
                "A.Managing CPU and memory.",
                "B. Providing an interface between users and hardware.",
                "C. Controlling the execution of programs.",
                "D. Designing computer hardware."
            ],
            key = "quiz_q2"
        )

        st.divider()

        st.subheader("3. What does RAM stand for?")

        q3 = st.radio(
            "Select your answer:",
            [
                "A. Read Access Memory",
                "B. Random Access Memory",
                "C. Run Active Memory",
                "D. Rapid Application Memory"
            ],
            key="quiz_q3"
        )

        if st.button("Submit Quiz"):
            score = 0
            if q1.startswith("B."):
                score += 1
            if q2.startswith("A."):
                score += 1
            if q3.startswith("B."):
                score += 1

            st.session_state.quiz_score = score
            st.session_state.quiz_submitted = True

        if st.session_state.quiz_submitted:


            st.divider()



            st.subheader("📊 Quiz Results")


            st.metric(
                "Your Score",
                f"{st.session_state.quiz_score}/3"
            )
            if st.session_state.quiz_score == 3:
                st.success("Excellent! You have a strong understanding of the material.")
            elif st.session_state.quiz_score >= 1:
                st.info("Good job! Keep Practising.")
            else:
                st.warning("You might want to review the material again.")

    else:
        st.warning("Please upload and process a pdf document first to enable the quiz feature.")


with tab4:
    st.header("📊 Learning Progress")
    st.write("Track your learning activity and performance")

    if st.session_state.document_processed:

        st.subheader("Progress Overview")

        col1,col2,col3 = st.columns(3)

        with col1:
            st.metric("Topics Covered", "8", "+2")

        with col2:
            st.metric("Quizzes Completed", "5", "+1")

        with col3:
            st.metric("Average Score", "80%", "+5%")

        st.divider()

        st.subheader("Topic-wise Progress")

        st.write("Operating systems")
        st.progress(0.85)

        st.write("Computer Networks")
        st.progress(0.65)

        st.write("Database Management")
        st.progress(0.75)

        st.divider()

        st.subheader("Quiz Performance")
        
        st.write("Quiz 1")
        st.progress(0.90)
        
        st.write("Quiz 2")
        st.progress(0.70)
        
        st.write("Quiz 3")
        st.progress(0.80)
        
        st.divider()

        st.subheader("Areas to Improve")

        st.warning("Database management - Needs more revision")

        st.info("Computer Networks - Focus on protocols and topologies")

    else:
        st.warning("Please upload and process a pdf document first to enable the progress tracking feature.")