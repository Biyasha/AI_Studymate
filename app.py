import streamlit as st 
import pymupdf 
from datetime import datetime 
import textwrap
import re
import base64
import html
import streamlit.components.v1 as components


st.set_page_config(
    page_title = "AI StudyMate",
     page_icon="✨",
     layout = "wide",
     initial_sidebar_state = "collapsed"
)

defaults = {
    "active_page": "Home",
    "extracted_pages" : [],
    "document_processed" : False,
    "document_name" : "",
    "document_size" : "",
    "document_uploaded_at":"",
    "theme" : "Light",
    "document_bytes": None,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

dark_mode = st.session_state.theme == "Dark"

if dark_mode:
    background = "#17121F"
    surface = "#241D2E"
    text = "#F7F2FC"
    muted = "#C7BBD5"
    border = "#40334F"
    upload_bg = "#2D2439"
    upload_text = "#F7F2FC"
    upload_button_bg = "#241D2E"
else:
    background = "#FBF9FE"
    surface = "#FFFFFF"
    text = "#21152F"
    muted = "#655A70"
    border = "#E9E0F1"
    upload_bg = "#FAF6FF"
    upload_text = "#21152F"
    upload_button_bg = "#FFFFFF"

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    :root {{
        --accent: #7C3AED;
        --accent-soft: #F1EAFE;
        --app-bg: {background};
        --surface: {surface};
        --app-text: {text};
        --muted-text: {muted};
        --app-border: {border};
    }}

    .stApp {{
        background: var(--app-bg);
        color: var(--app-text);
        font-family: 'Inter', sans-serif;
    }}

    .block-container {{
        max-width: 1480px;
        width: 100%;
        padding: 1.6rem 2rem 3rem;
    }}

    h1, h2, h3, h4, p, label, [data-testid="stMarkdownContainer"] {{
        color: var(--app-text);
    }}

    h1, h2, h3 {{
        letter-spacing: -0.025em;
    }}

    [data-testid="stHeader"] {{
        background: transparent;
    }}

    [data-testid="stHorizontalBlock"], [data-testid="column"] {{
        min-width: 0;
    }}

    div.stButton > button, div.stDownloadButton > button {{
        background: var(--surface);
        color: var(--app-text) !important;
        border: 1px solid var(--app-border);
        border-radius: 12px;
        min-height: 43px;
        font-weight: 600;
        transition: border-color .18s ease, background .18s ease, transform .18s ease;
    }}

    div.stButton > button:hover, div.stDownloadButton > button:hover {{
        background: {upload_bg};
        color: #7C3AED !important;
        border-color: #A78BFA;
        transform: translateY(-1px);
    }}

    div.stButton > button[kind="primary"] {{
        background: linear-gradient(135deg, #8B5CF6, #6D28D9);
        color: #FFFFFF !important;
        border: 0;
    }}

    [data-testid="stFileUploaderDropzone"] {{
        background: {upload_bg} !important;
        border: 2px dashed #A78BFA !important;
        border-radius: 16px !important;
        padding: 22px 14px !important;
    }}

    [data-testid="stFileUploaderDropzone"]:hover {{
        border-color: #7C3AED !important;
    }}

    [data-testid="stFileUploaderDropzone"] button {{
        background: {upload_button_bg} !important;
        color: {upload_text} !important;
        border: 1px solid #A78BFA !important;
        border-radius: 10px !important;
    }}

    [data-testid="stFileUploaderDropzone"] small,
    [data-testid="stFileUploaderDropzone"] span {{
        color: {muted} !important;
    }}

    [data-testid="stAlert"] {{
        background: {surface} !important;
        border: 1px solid {border} !important;
        border-radius: 13px !important;
    }}

    [data-testid="stAlert"] p {{
        color: {text} !important;
    }}

    [data-testid="stProgress"] > div > div > div {{
        background: #7C3AED !important;
    }}

    [data-testid="stChatMessage"] {{
        background: transparent !important;
        border: none !important;
        padding: 8px 4px !important;
    }}

    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {{
        background: {upload_bg} !important;
        border: 1px solid #D8C5F3 !important;
        border-radius: 16px !important;
        margin-left: 14% !important;
        padding: 13px !important;
    }}

    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {{
        background: {surface} !important;
        border: 1px solid {border} !important;
        border-radius: 16px !important;
        margin-right: 8% !important;
        padding: 13px !important;
    }}

    [data-testid="stChatMessage"] p {{
        color: {text} !important;
        font-size: 14px !important;
        line-height: 1.7 !important;
    }}

    [data-testid="stChatInput"] {{
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
    }}

    [data-testid="stChatInput"] > div {{
        background: {surface} !important;
        border: 1px solid #C4A7F7 !important;
        border-radius: 16px !important;
        box-shadow: 0 3px 12px rgba(124, 58, 237, 0.08) !important;
    }}

    [data-testid="stChatInput"] textarea {{
        background: transparent !important;
        color: {text} !important;
        -webkit-text-fill-color: {text} !important;
    }}

    [data-testid="stChatInput"] textarea::placeholder {{
        color: {muted} !important;
        -webkit-text-fill-color: {muted} !important;
    }}

    [data-testid="stTabs"] button[role="tab"] {{
        font-weight: 600;
    }}

    [data-testid="stMetric"] {{
        background: {surface};
        border: 1px solid {border};
        border-radius: 15px;
        padding: 14px 16px;
    }}

    .summary-intro {{
        background: {upload_bg};
        border: 1px solid {border};
        border-left: 4px solid #8B5CF6;
        border-radius: 14px;
        padding: 17px 19px;
        margin: 8px 0 12px;
        line-height: 1.8;
        color: {text};
    }}

    .topic-row {{
        display: grid;
        grid-template-columns: 150px minmax(80px, 1fr) 35px;
        align-items: center;
        gap: 12px;
        margin: 11px 0;
        color: {text};
        font-size: 13px;
    }}

    .topic-track {{
        height: 11px;
        border-radius: 20px;
        background: {border};
        overflow: hidden;
    }}

    .topic-fill {{
        height: 100%;
        border-radius: 20px;
        background: linear-gradient(90deg, #A78BFA, #7C3AED);
    }}

    .topic-count {{
        color: {muted};
        text-align: right;
        font-variant-numeric: tabular-nums;
    }}

    .concept-map {{
        background: {upload_bg};
        border: 1px solid {border};
        border-radius: 18px;
        padding: 22px;
        margin-top: 12px;
    }}

    .concept-map-center {{
        width: fit-content;
        max-width: 100%;
        margin: 0 auto 18px;
        padding: 12px 22px;
        border-radius: 13px;
        color: #FFFFFF;
        font-weight: 700;
        text-align: center;
        background: linear-gradient(135deg, #8B5CF6, #6D28D9);
        box-shadow: 0 5px 16px rgba(124, 58, 237, .18);
    }}

    .concept-map-nodes {{
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 10px;
    }}

    .concept-map-node {{
        padding: 9px 14px;
        border: 1px solid #C4A7F7;
        border-radius: 999px;
        background: {surface};
        color: {text};
        font-size: 13px;
        font-weight: 600;
    }}

    .stCaption, [data-testid="stCaptionContainer"] {{
        color: {muted} !important;
    }}

    @media (max-width: 900px) {{
        .block-container {{ padding: 1rem 1rem 2rem; }}
        .topic-row {{ grid-template-columns: 105px minmax(60px, 1fr) 28px; gap: 8px; }}
    }}
    /* Main selectbox and multiselect */
    div[data-baseweb="select"] > div {{
        background-color: #FFFFFF !important;
        border: 1px solid #DED9E8 !important;
        border-radius: 9px !important;
        color: #29263A !important;
        box-shadow: none !important;
    }}

    /* Selectbox arrow section */
    div[data-baseweb="select"] svg {{
        fill: #625B70 !important;
        color: #625B70 !important;
    }}

    /* Dropdown popup */
    div[data-baseweb="popover"],
    div[data-baseweb="popover"] > div,
    div[role="listbox"] {{
        background-color: #FFFFFF !important;
        border: 1px solid #E5E0EA !important;
        border-radius: 9px !important;
    }}

    /* Dropdown options */
    li[role="option"],
    div[role="option"] {{
        background-color: #FFFFFF !important;
        color: #29263A !important;
    }}

    /* Hover and selected options */
    li[role="option"]:hover,
    div[role="option"]:hover,
    li[aria-selected="true"],
    div[aria-selected="true"] {{
        background-color: #FCEEF3 !important;
        color: #713D56 !important;
    }}

    /* Multiselect input area */
    div[data-baseweb="select"] input {{
        background-color: #FFFFFF !important;
        color: #29263A !important;
    }}

    /* Selected multiselect tags */
    span[data-baseweb="tag"] {{
        background-color: #FCE1EA !important;
        color: #813D59 !important;
        border-radius: 6px !important;
    }}

    /* Info messages */
    div[data-testid="stAlert"] {{
        background-color: #FCEEF3 !important;
        border: 1px solid #F3D4E0 !important;
        border-radius: 10px !important;
    }}

    div[data-testid="stAlert"] p,
    div[data-testid="stAlert"] span {{
        color: #713D56 !important;
    }}

    /* General text inputs */
    .stTextInput input,
    .stTextArea textarea {{
        background-color: #FFFFFF !important;
        color: #29263A !important;
        border: 1px solid #DED9E8 !important;
    }}


    /* Selected and hovered options */
    li[role="option"]:hover,
    div[role="option"]:hover,
    li[aria-selected="true"],
    div[aria-selected="true"] {{
        background: #FCEEF3 !important;
        color: #713D56 !important;
    }}

    /* Multiselect selected tags */
    .stMultiSelect span[data-baseweb="tag"] {{
        background-color: #FCE1EA !important;
        color: #813D59 !important;
    }}

    /* =================================
    INFO / NOTIFICATION BOXES
    ================================= */

    div[data-testid="stAlert"],
    div[data-testid="stAlert"] > div,
    div[data-testid="stAlertContentInfo"] {{
        background-color: #FCEEF3 !important;
        background: #FCEEF3 !important;
        border: 1px solid #F3D4E0 !important;
        border-radius: 9px !important;
        color: #713D56 !important;
    }}

    div[data-testid="stAlert"] p,
    div[data-testid="stAlert"] span {{
        color: #713D56 !important;
    }}

    /* Remove dark widget shadows */
    .stSelectbox div[data-baseweb="select"] > div,
    .stMultiSelect div[data-baseweb="select"] > div {{
        box-shadow: none !important;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# BRANDING

logo_col, name_col = st.columns([0.08, 0.92])

with logo_col:
    st.markdown("## ✨")

with name_col:
    st.markdown("### AI StudyMate")
    st.caption("Understand more. Learn smarter.")

# ==========================
# NAVIGATION BAR
# ==========================

col1, col2, col3, col4, col5, col6 = st.columns(
    [1, 1.3, 1.3, 1, 1.2, 0.8]
)

with col1:
    if st.button("🏠 Home", use_container_width=True):
        st.session_state.active_page = "Home"
        st.rerun()

with col2:
    if st.button("💬 AI Assistant", use_container_width=True):
        st.session_state.active_page = "AI Assistant"
        st.rerun()

with col3:
    if st.button("▦ Study Tools", use_container_width=True):
        st.session_state.active_page = "Study Tools"
        st.rerun()

with col4:
    if st.button("📊 Analytics", use_container_width=True):
        st.session_state.active_page = "Analytics"
        st.rerun()

with col5:
    if st.button("☁ Upload PDF", use_container_width=True):
        st.session_state.active_page = "Home"
        st.rerun()

with col6:
    if st.button("☀ / 🌙", use_container_width=True):
        st.session_state.theme = (
            "Dark" if st.session_state.theme == "Light" else "Light"
        )
        st.rerun()

st.divider()

# ==========================
# HOME HERO SECTION
# ==========================

if st.session_state.active_page == "Home":

    left, right = st.columns([1.7, 1], gap="large")

    # LEFT SIDE
    with left:

        st.write("")
        st.markdown(":violet[✨ YOUR LEARNING SPACE]")

        st.title(
            "Make every :violet[study session] count."
        )

        st.write(
            "Turn your PDFs into clear explanations, "
            "quick summaries, practice quizzes and "
            "track your learning progress."
        )

        st.write("")

        button1, button2 = st.columns(2)

        with button1:
            if st.button(
                "＋ Upload Study Material",
                type="primary",
                use_container_width=True
            ):
                st.session_state.show_upload = True
                st.rerun()

        with button2:
            if st.button(
                "▷ Continue Learning",
                use_container_width=True
            ):
                if st.session_state.document_processed:
                    st.session_state.active_page = "AI Assistant"
                    st.rerun()
                else:
                    st.info("Upload a PDF to start learning.")

    # RIGHT SIDE - PDF UPLOAD

    with right:

        st.write("")

        with st.container(border=True):

            st.markdown(
                """
                <div class="upload-heading">
                    📄 Upload Your Study Material
                </div>

                <div class="upload-description">
                    PDF documents · Notes · Textbooks
                </div>
                """,
                unsafe_allow_html=True
            )

            st.markdown(
                """
                <div style="
                    text-align:center;
                    padding:5px 0 12px;
                    color:#7C3AED;
                    font-size:38px;
                ">
                    ☁
                </div>
                """,
                unsafe_allow_html=True
            )

            st.markdown(
                """
                <p style="text-align:center;font-weight:600;">
                    Drag and drop your PDF here
                </p>
                <p style="text-align:center;color:#81758F;font-size:12px;">
                    or choose a file from your computer
                </p>
                """,
                unsafe_allow_html=True
            )

            uploaded_file = st.file_uploader(
                "Browse Files",
                type=["pdf"],
                label_visibility="collapsed",
                key="home_pdf"
            )

            if uploaded_file is not None:

                file_size = len(uploaded_file.getvalue()) / (1024 * 1024)

                st.markdown(
                    f"""
                    <div style="
                        background:{upload_bg};
                        border:1px solid #A78BFA;
                        border-radius:12px;
                        padding:14px;
                        margin-top:12px;
                    ">
                        <div style="font-size:14px;font-weight:600;color:{text};">
                            📄 {uploaded_file.name}
                        </div>
                        <div style="font-size:12px;color:{muted};margin-top:5px;">
                            {file_size:.2f} MB · PDF document
                        </div>
                        <div style="
                            margin-top:10px;
                            color:#16A34A;
                            font-size:12px;
                            font-weight:600;
                        ">
                            ✓ File selected — ready to process
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                if st.button(
                    "✨ Process Document",
                    type="primary",
                    use_container_width=True,
                    key="process_home_pdf"
                ):

                    try:
                        extracted_pages = []

                        with pymupdf.open(
                            stream=uploaded_file.getvalue(),
                            filetype="pdf"
                        ) as pdf:

                            for page_number, page in enumerate(pdf, start=1):

                                extracted_pages.append({
                                    "page_number": page_number,
                                    "text": re.sub(r"[\\x00-\\x08\\x0B\\x0C\\x0E-\\x1F\\uFFFD]", " ", page.get_text())
                                })

                        st.session_state.extracted_pages = extracted_pages
                        st.session_state.document_bytes = uploaded_file.getvalue()
                        st.session_state.document_name = uploaded_file.name
                        st.session_state.document_size = f"{file_size:.2f} MB"
                        st.session_state.document_uploaded_at = (
                            datetime.now().strftime("%d %b %Y")
                        )
                        st.session_state.document_processed = True

                        
                    except Exception as e:
                        st.error(f"Processing failed: {e}")

            if st.session_state.document_processed:

                st.markdown(
                    f"""
                    <div style="
                        background:{upload_bg};
                        border:1px solid #86CFA7;
                        border-radius:10px;
                        padding:12px;
                        margin-top:12px;
                        color:{text};
                    ">
                        <span style="color:#22A06B;font-weight:700;">
                            ✓ Document Ready
                        </span>
                        <div style="font-size:13px;margin-top:5px;">
                            {st.session_state.document_name}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    # ==========================
    # LEARNING STATISTICS
    # ==========================

    st.write("")
    st.write("")

    stat1, stat2, stat3, stat4 = st.columns(4)

    with stat1:
        with st.container(border=True):
            st.markdown("### 📄")
            document_count = 1 if st.session_state.document_processed else 0
            st.metric(
                label="Documents",
                value=document_count
            )

    with stat2:
        with st.container(border=True):
            st.markdown("### 📖")
            st.metric(
                label="Topics Covered",
                value="—"
            )

    with stat3:
        with st.container(border=True):
            st.markdown("### ☑️")
            st.metric(
                label="Quizzes Taken",
                value="—"
            )

    with stat4:
        with st.container(border=True):
            st.markdown("### 📊")
            st.metric(
                label="Average Score",
                value="—"
            )


    # ==========================
    # QUICK ACCESS SECTION
    # ==========================

    st.write("")
    st.write("")

    st.subheader("⚡ Quick Access")
    st.caption("Jump into your study tools")

    quick1, quick2, quick3, quick4 = st.columns(4)

    # AI ASSISTANT
    with quick1:
        with st.container(border=True):
            st.markdown("## 💬")
            st.markdown("### AI Assistant")
            st.caption("Ask questions and understand concepts from your PDF.")

            if st.button("Open Assistant →", key="quick_assistant", use_container_width=True):
                st.session_state.active_page = "AI Assistant"
                st.rerun()

    # SMART SUMMARY
    with quick2:
        with st.container(border=True):
            st.markdown("## 📄")
            st.markdown("### Smart Summary")
            st.caption("Get important points and chapter summaries.")

            if st.button("Open Summary →", key="quick_summary", use_container_width=True):
                st.session_state.active_page = "Smart Summary"
                st.rerun()

    # QUIZ AND FLASHCARDS
    with quick3:
        with st.container(border=True):
            st.markdown("## 🧠")
            st.markdown("### Quiz & Flashcards")
            st.caption("Practise questions and revise important concepts.")

            if st.button("Start Practising →", key="quick_quiz", use_container_width=True):
                st.session_state.active_page = "Study Tools"
                st.rerun()

    # ANALYTICS
    with quick4:
        with st.container(border=True):
            st.markdown("## 📊")
            st.markdown("### Analytics")
            st.caption("Track your learning progress and performance.")

            if st.button("View Progress →", key="quick_analytics", use_container_width=True):
                st.session_state.active_page = "Analytics"
                st.rerun()

    # ==================================
    # RECENT DOCUMENTS AND LEARNING
    # ==================================

    st.write("")
    st.write("")

    left, right = st.columns([1.5, 1.1], gap="large")

    # RECENT DOCUMENTS
    with left:
        st.subheader("🕒 Recent Documents")
        st.caption("Your recently uploaded study materials")

        with st.container(border=True):

            if st.session_state.document_processed:

                col1, col2 = st.columns([3, 1])

                with col1:
                    st.markdown("### 📕")
                    st.markdown(f"**{st.session_state.document_name}**")

                    st.caption(
                        f"Uploaded: {st.session_state.document_uploaded_at} "
                        f"· {len(st.session_state.extracted_pages)} pages"
                    )

                with col2:
                    st.write("")

                    if st.button(
                        "Open →",
                        key="open_recent_document",
                        use_container_width=True
                    ):
                        st.session_state.active_page = "Document Viewer"
                        st.rerun()

            else:
                st.markdown(
                    f"""
                    <div style="
                        text-align:center;
                        padding:35px 15px;
                        border:1px dashed #A78BFA;
                        border-radius:14px;
                        background:{upload_bg};
                    ">
                        <div style="font-size:35px;">📚</div>
                        <h4 style="color:#A78BFA;">No documents yet</h4>
                        <p style="color:{muted};">
                            Upload your first study material to get started.
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    # LEARNING PROGRESS
    with right:
        st.subheader("🎯 Your Learning Progress")

        with st.container():
            st.markdown("### Learning Overview")

            document_count = (
                1 if st.session_state.document_processed else 0
            )

            st.caption("Your study activity at a glance")

            progress_value = 100 if document_count else 0

            st.markdown(
                f"""
                <div style="
                    width:100%;
                    height:9px;
                    background:{border};
                    border-radius:20px;
                    overflow:hidden;
                    margin-top:8px;
                ">
                    <div style="
                        width:{progress_value}%;
                        height:100%;
                        background:linear-gradient(90deg,#A78BFA,#7C3AED);
                        border-radius:20px;
                    "></div>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.divider()
            st.markdown("**Learning Activity**")

            activity = [
                ("📄", "Documents Processed", str(document_count)),
                ("📚", "Topics Covered", "—"),
                ("🧠", "Quizzes Taken", "—"),
                ("🔄", "Revision Pending", "—")
            ]

            for icon, label, value in activity:
                c1, c2 = st.columns([3, 1])

                with c1:
                    st.write(f"{icon} {label}")

                with c2:
                    st.markdown(f"**{value}**")


# ==================================
# DOCUMENT VIEWER
# ==================================

elif st.session_state.active_page == "Document Viewer":

    st.markdown("## 📚 Study Workspace")

    if st.button("← Back to Home"):
        st.session_state.active_page = "Home"
        st.rerun()

    if st.session_state.document_processed:

        left, right = st.columns([1, 2.2], gap="large")

        with left:
            st.subheader("📄 Document Details")

            st.write(st.session_state.document_name)

            st.caption(
                f"{len(st.session_state.extracted_pages)} pages"
            )

            st.caption(st.session_state.document_size)

            st.divider()

            st.subheader("Quick Actions")

            if st.button("💬 Ask AI about this PDF", use_container_width=True):
                st.session_state.active_page = "AI Assistant"
                st.rerun()

        with right:
            st.subheader("📖 Document Preview")

            if st.session_state.document_bytes:
                st.pdf(
                    st.session_state.document_bytes,
                    height=850
                )
            else:
                st.warning("Please upload your PDF again.")

    else:
        st.info("Please upload a document first.")


# ==========================================
# AI ASSISTANT PAGE
# ==========================================

if st.session_state.active_page == "AI Assistant":

    st.title("💬 AI Study Assistant")
    st.caption(
        "Ask questions from your uploaded PDF and get clear, "
        "source-backed answers."
    )

    st.write("")

    # Initialize chat history
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "pending_question" not in st.session_state:
        st.session_state.pending_question = None

    # Three-column layout
    left_col, center_col, right_col = st.columns(
        [1, 2.8, 1.2],
        gap="medium"
    )

    # --------------------------------------
    # LEFT PANEL - CURRENT DOCUMENT
    # --------------------------------------

    with left_col:

        with st.container(border=True):

            st.subheader("📄 Current Document")

            if st.session_state.document_processed:

                st.markdown(
                    f"**{st.session_state.document_name}**"
                )

                st.markdown(
                    """
                    <div style="
                        background:#F0EAFB;
                        color:#6D28D9;
                        border:1px solid #D8C5F3;
                        border-radius:12px;
                        padding:10px;
                        font-size:13px;
                        font-weight:600;
                        text-align:center;
                    ">
                        ✓ Document Processed
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                st.caption(
                    f"{len(st.session_state.extracted_pages)} pages"
                )

            else:

                st.markdown(
                    """
                    <div style="
                        background:#F3ECFC;
                        color:#655A70;
                        padding:14px;
                        border-radius:12px;
                        font-size:14px;
                    ">
                        📄 No document uploaded yet.
                        <br>
                        Upload a PDF to begin.
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            st.divider()

            st.subheader("Document Actions")

            if st.button(
                "📖 View Document",
                use_container_width=True
            ):
                st.session_state.active_page = "Document Viewer"
                st.rerun()

            if st.button(
                "🗑️ Clear Chat",
                use_container_width=True
            ):
                st.session_state.chat_history = []
                st.rerun()


    # --------------------------------------
    # CENTER PANEL - CHAT INTERFACE
    # --------------------------------------

    with center_col:

        st.subheader("Study Conversation")

        # Main chat workspace
        with st.container(border=True, height=560):

            if not st.session_state.document_processed:

                st.markdown(
                    """
                    <div style="
                        background:#F3ECFC;
                        border-radius:14px;
                        padding:30px;
                        text-align:center;
                        margin-top:100px;
                    ">
                        <div style="font-size:42px;">📄</div>
                        <h3 style="color:#7C3AED;">
                            Your study space is waiting!
                        </h3>
                        <p style="color:#655A70;">
                            Upload and process a PDF to start
                            asking questions about your document.
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            else:

                if not st.session_state.chat_history:

                    st.markdown(
                        """
                        <div style="
                            background:#F3ECFC;
                            border-radius:14px;
                            padding:25px;
                            text-align:center;
                        ">
                            <div style="font-size:38px;">✨</div>
                            <h3 style="color:#7C3AED;">
                                Welcome to AI StudyMate!
                            </h3>
                            <p style="color:#655A70;">
                                Your document is ready.
                                Ask anything about its contents.
                            </p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                for message in st.session_state.chat_history:

                    with st.chat_message(message["role"]):
                        st.markdown(message["content"])

        # Chat input outside the scrolling workspace
        if st.session_state.document_processed:

           
        # Chat input
            question = st.chat_input(
                "Ask a question about your document..."
            )

            # Check whether a suggested question was clicked
            if st.session_state.pending_question:

                question = st.session_state.pending_question
                st.session_state.pending_question = None

            # Process the question
            if question:

                st.session_state.chat_history.append(
                    {
                        "role": "user",
                        "content": question
                    }
                )

                st.session_state.chat_history.append(
                    {
                        "role": "assistant",
                        "content": (
                            "Your question has been received! "
                            "Real PDF-based AI answers will be "
                            "connected during backend integration."
                        )
                    }
                )

                st.rerun()



    
    # --------------------------------------
    # RIGHT PANEL - SUGGESTED QUESTIONS
    # --------------------------------------

    with right_col:

        with st.container(border=True):

            st.subheader("💡 Suggested Questions")

            st.caption(
                "Click a question to ask AI StudyMate."
            )

            suggested_questions = [
                "What is this document about?",
                "Explain the main concepts.",
                "What are the important topics?",
                "Summarize this document.",
                "Give me exam preparation tips."
            ]

            if st.session_state.document_processed:

                for index, suggestion in enumerate(
                    suggested_questions
                ):

                    if st.button(
                        f"💬 {suggestion}  →",
                        key=f"suggested_question_{index}",
                        use_container_width=True
                    ):

                        st.session_state.pending_question = suggestion
                        st.rerun()

            else:

                st.info(
                    "Upload a PDF to explore suggested questions."
                )

        with st.container(border=True):

            st.subheader("✨ Study Tip")

            st.write(
                "Ask specific questions about your PDF "
                "to get more useful explanations."
            )

# ==========================================
# STUDY TOOLS PAGE
# ==========================================

elif st.session_state.active_page == "Study Tools":

    st.title("🧠 Study Tools")
    st.caption(
        "Practise, revise and strengthen your understanding "
        "using your uploaded study material."
    )

    if not st.session_state.document_processed:

        st.info("Please upload and process a PDF before using Study Tools.")

        if st.button("← Go to Home"):
            st.session_state.active_page = "Home"
            st.rerun()

    else:

        st.markdown(f"**Current document:** {st.session_state.document_name}")
        st.caption(
            f"{len(st.session_state.extracted_pages)} pages available"
        )

        st.divider()

        quiz_tab, flashcard_tab = st.tabs([
            "📝 Quiz Generator",
            "📚 Flashcards"
        ])

        # ==================================
        # QUIZ GENERATOR
        # ==================================

        with quiz_tab:

            st.subheader("📝 Create Your Quiz")

            st.write(
                "Customize your quiz according to your learning goals."
            )

            with st.container(border=True):

                st.markdown("#### Quiz Preferences")

                col1, col2 = st.columns(2)

                with col1:

                    question_count = st.slider(
                        "Number of questions",
                        min_value=5,
                        max_value=30,
                        value=10,
                        step=5,
                        key="quiz_question_count"
                    )

                    difficulty = st.selectbox(
                        "Difficulty level",
                        ["Easy", "Medium", "Hard", "Mixed"],
                        key="quiz_difficulty"
                    )

                    question_types = st.multiselect(
                        "Question formats",
                        [
                            "Multiple Choice",
                            "True / False"
                        ],
                        default=["Multiple Choice"],
                        key="quiz_question_types"
                    )

                with col2:

                    quiz_scope = st.selectbox(
                        "Quiz content",
                        [
                            "Entire Document",
                            "Selected Pages"
                        ],
                        key="quiz_scope"
                    )

                    if quiz_scope == "Selected Pages":

                        quiz_pages = st.multiselect(
                            "Select PDF pages",
                            options=[
                                page["page_number"]
                                for page in st.session_state.extracted_pages
                            ],
                            default=[],
                            key="quiz_pages"
                        )

                    else:
                        quiz_pages = [
                            page["page_number"]
                            for page in st.session_state.extracted_pages
                        ]

                    show_hints = st.checkbox(
                        "Enable hints",
                        value=True,
                        key="quiz_hints"
                    )

                    show_explanations = st.checkbox(
                        "Show answer explanations",
                        value=True,
                        key="quiz_explanations"
                    )

                st.divider()

                if st.button(
                    "✨ Generate My Quiz",
                    type="primary",
                    use_container_width=True,
                    disabled=(
                        not question_types or not quiz_pages
                    )
                ):

                    st.session_state.quiz_preferences = {
                        "question_count": question_count,
                        "difficulty": difficulty,
                        "question_types": question_types,
                        "pages": quiz_pages,
                        "show_hints": show_hints,
                        "show_explanations": show_explanations
                    }

                    st.info(
                        "Your quiz preferences are saved. "
                        "Gemini question generation will be connected next."
                    )

            st.write("")

            st.markdown("#### How it works")

            step1, step2, step3 = st.columns(3)

            with step1:
                st.markdown("### 01")
                st.markdown("**Customize**")
                st.caption("Choose your quiz preferences.")

            with step2:
                st.markdown("### 02")
                st.markdown("**Generate**")
                st.caption("Create questions from your PDF.")

            with step3:
                st.markdown("### 03")
                st.markdown("**Practise**")
                st.caption("Answer questions and check your score.")

        # ==================================
        # FLASHCARDS
        # ==================================

        with flashcard_tab:

            st.subheader("📚 Flashcard Studio")

            st.write(
                "Create digital flashcards to remember "
                "definitions and important concepts."
            )

            with st.container(border=True):

                st.markdown("#### Flashcard Preferences")

                card_count = st.slider(
                    "Number of flashcards",
                    min_value=5,
                    max_value=30,
                    value=10,
                    step=5,
                    key="flashcard_count"
                )

                card_scope = st.selectbox(
                    "Content selection",
                    [
                        "Entire Document",
                        "Selected Pages"
                    ],
                    key="flashcard_scope"
                )

                if card_scope == "Selected Pages":

                    flashcard_pages = st.multiselect(
                        "Choose pages for flashcards",
                        options=[
                            page["page_number"]
                            for page in st.session_state.extracted_pages
                        ],
                        default=[],
                        key="flashcard_pages"
                    )

                else:

                    flashcard_pages = [
                        page["page_number"]
                        for page in st.session_state.extracted_pages
                    ]

                if st.button(
                    "✨ Generate Flashcards",
                    type="primary",
                    use_container_width=True,
                    disabled=not flashcard_pages
                ):

                    st.session_state.flashcard_preferences = {
                        "card_count": card_count,
                        "pages": flashcard_pages
                    }

                    st.info(
                        "Your flashcard preferences are saved. "
                        "Gemini flashcard generation will be connected next."
                    )

            st.divider()

            st.markdown("#### How to use Flashcards")

            st.markdown(
                """
                1. Read the question or concept.
                2. Think of the answer yourself.
                3. Reveal the answer.
                4. Mark the card as **Known** or **Need Revision**.
                """
            )

            st.info(
                "Your flashcards will appear here after "
                "the generation feature is connected."
            )


# ==========================================
# SMART SUMMARY PAGE
# ==========================================


elif st.session_state.active_page == "Smart Summary":

    import re
    from collections import Counter

    st.title("📄 Smart Summary")
    st.caption("Understand your study material through visual summaries and interactive learning.")

    # ----------------------------------
    # CHECK DOCUMENT
    # ----------------------------------

    if not st.session_state.document_processed:

        st.info("Upload and process a PDF first to generate your Smart Summary.")

    else:

        pages = st.session_state.extracted_pages

        # Combine extracted PDF text
        full_text = "\n".join(
            page.get("text", "") for page in pages
        )

        # Remove empty content
        clean_text = re.sub(r"\s+", " ", full_text).strip()

        if not clean_text:

            st.warning(
                "No readable text was extracted from this PDF. "
                "It may contain scanned images."
            )

        else:

            # ----------------------------------
            # TEXT ANALYSIS
            # ----------------------------------

            sentences = re.split(
                r"(?<=[.!?])\s+",
                clean_text
            )

            sentences = [
                sentence.strip()
                for sentence in sentences
                if len(sentence.split()) >= 5
            ]

            stop_words = {
                "about", "above", "after", "again", "against",
                "being", "below", "between", "could", "does",
                "doing", "during", "each", "from", "further",
                "have", "having", "into", "itself", "just",
                "more", "most", "other", "over", "same",
                "some", "such", "than", "that", "their",
                "them", "then", "there", "these", "they",
                "this", "those", "through", "under", "until",
                "very", "what", "when", "where", "which",
                "while", "with", "would", "your", "will",
                "shall", "also", "been", "were", "from",
                "using", "used", "use", "can", "may",
                "the", "and", "for", "are", "was",
                "you", "not", "but", "all", "any",
                "its", "our", "out", "has", "had",
                "who", "how", "why", "one", "two",
                "per", "each", "within", "without"
            }

            words = re.findall(
                r"\b[a-zA-Z]{4,}\b",
                clean_text.lower()
            )

            filtered_words = [
                word for word in words
                if word not in stop_words
            ]

            word_counts = Counter(filtered_words)

            top_keywords = word_counts.most_common(8)

            total_words = len(clean_text.split())
            total_pages = len(pages)

            # ----------------------------------
            # PAGE HEADER
            # ----------------------------------

            st.write("")

            st.markdown(
                f"### 📘 {st.session_state.document_name}"
            )

            st.caption(
                f"{total_pages} pages · "
                f"{total_words:,} words extracted"
            )

            # ----------------------------------
            # SUMMARY SETTINGS
            # ----------------------------------

            settings1, settings2, settings3 = st.columns(3)

            with settings1:
                summary_type = st.selectbox(
                    "Summary Type",
                    ["Detailed", "Short", "Exam-focused"],
                    key="summary_type_visual"
                )

            with settings2:
                summary_scope = st.selectbox(
                    "Summary Scope",
                    ["Whole Document", "Selected Pages"],
                    key="summary_scope_visual"
                )

            with settings3:
                language = st.selectbox(
                    "Language",
                    ["English"],
                    key="summary_language_visual"
                )

            if summary_scope == "Selected Pages":

                selected_pages = st.multiselect(
                    "Choose pages",
                    options=list(range(1, total_pages + 1)),
                    default=[1] if total_pages else []
                )

                selected_page_data = [
                    page for page in pages
                    if page["page_number"] in selected_pages
                ]

            else:
                selected_page_data = pages

            selected_text = " ".join(
                page.get("text", "")
                for page in selected_page_data
            )

            selected_text = re.sub(
                r"\s+",
                " ",
                selected_text
            ).strip()

            if st.button(
                "✨ Generate Visual Summary",
                type="primary",
                use_container_width=True,
                disabled=not selected_text
            ):

                st.session_state.summary_generated = True
                st.session_state.summary_for_document = (
                    st.session_state.document_name
                )

                st.session_state.summary_text = selected_text
                st.session_state.selected_concept = None

                st.rerun()

            # Only show results for the document used to generate them
            summary_ready = (
                st.session_state.get("summary_generated", False)
                and st.session_state.get("summary_for_document")
                == st.session_state.document_name
            )

            if not summary_ready:

                st.info(
                    "Choose your settings and click "
                    "'Generate Visual Summary' to explore your document."
                )

            else:

                st.divider()

                # Analyze selected content
                summary_words = re.findall(
                    r"\b[a-zA-Z]{4,}\b",
                    selected_text.lower()
                )

                summary_words = [
                    word for word in summary_words
                    if word not in stop_words
                ]

                summary_counts = Counter(summary_words)

                summary_keywords = summary_counts.most_common(8)

                summary_sentences = re.split(
                    r"(?<=[.!?])\s+",
                    selected_text
                )

                summary_sentences = [
                    sentence.strip()
                    for sentence in summary_sentences
                    if len(sentence.split()) >= 5
                ]

                # ----------------------------------
                # FOUR SUMMARY TABS
                # ----------------------------------

                tab1, tab2, tab3, tab4 = st.tabs([
                    "📖 Overview",
                    "💡 Key Concepts",
                    "📚 Chapter-wise",
                    "⭐ Important Points"
                ])

                # ==================================
                # TAB 1 - OVERVIEW
                # ==================================

                with tab1:

                    st.subheader("Your Document at a Glance")

                    metric1, metric2, metric3 = st.columns(3)

                    with metric1:
                        st.metric(
                            "Pages",
                            len(selected_page_data)
                        )

                    with metric2:
                        st.metric(
                            "Words",
                            f"{len(selected_text.split()):,}"
                        )

                    with metric3:
                        st.metric(
                            "Key Terms",
                            len(summary_keywords)
                        )

                    st.divider()

                    st.subheader("📊 Most Frequent Topics")

                    if summary_keywords:

                        max_frequency = max(count for _, count in summary_keywords) or 1

                        chart_html = f"""
                        <div style="
                            background: {surface};
                            border: 1px solid {border};
                            border-radius: 16px;
                            padding: 20px;
                        ">
                        """

                        for keyword, frequency in summary_keywords:

                            width = (frequency / max_frequency) * 100

                            chart_html += f"""
                            <div style="
                                display: grid;
                                grid-template-columns: 130px 1fr 35px;
                                align-items: center;
                                gap: 12px;
                                margin: 13px 0;
                                color: {text};
                                font-size: 13px;
                            ">

                                <span>{html.escape(keyword.title())}</span>

                                <div style="
                                    background: {border};
                                    height: 12px;
                                    border-radius: 20px;
                                    overflow: hidden;
                                ">
                                    <div style="
                                        width: {width:.1f}%;
                                        height: 100%;
                                        background: linear-gradient(90deg, #A78BFA, #7C3AED);
                                        border-radius: 20px;
                                    "></div>
                                </div>

                                <span style="color: {muted}; text-align: right;">
                                    {frequency}
                                </span>

                            </div>
                            """

                        chart_html += "</div>"

                        st.html(chart_html)

                    else:
                        st.info("Not enough readable text to display topic frequency.")

                    st.subheader("📝 Document Introduction")

                    if summary_sentences:
                        intro_count = 2 if summary_type == "Short" else 3 if summary_type == "Exam-focused" else 5
                        intro_preview = html.escape(" ".join(summary_sentences[:intro_count]))
                        st.markdown(
                            f'<div class="summary-intro">{intro_preview}</div>',
                            unsafe_allow_html=True
                        )
                        st.caption(
                            "Preview generated from extracted PDF text. "
                            "AI-written summaries will be connected during backend integration."
                        )

                    st.divider()

                    st.subheader("✨ Frequently Mentioned Terms")

                    if summary_keywords:

                        takeaway_columns = st.columns(2)

                        for index, (word, count) in enumerate(
                            summary_keywords[:6]
                        ):

                            with takeaway_columns[index % 2]:

                                with st.container(border=True):

                                    st.markdown(
                                        f"### {word.title()}"
                                    )

                                    st.caption(
                                        f"Appears {count} times in the selected text."
                                    )

                    st.caption(
                        "These cards show term frequency only; they are not AI-generated takeaways."
                    )

                # ==================================
                # TAB 2 - KEY CONCEPTS
                # ==================================

                with tab2:

                    st.subheader("🧠 Explore Key Concepts")

                    st.write(
                        "Select a concept to explore its surrounding "
                        "text and PDF page reference."
                    )

                    if summary_keywords:

                        concept_columns = st.columns(2)

                        for index, (word, count) in enumerate(
                            summary_keywords[:8]
                        ):

                            with concept_columns[index % 2]:

                                if st.button(
                                    f"💡 {word.title()}  ·  {count}",
                                    key=f"concept_{index}",
                                    use_container_width=True
                                ):

                                    st.session_state.selected_concept = word

                        if (
                            st.session_state.get("selected_concept") not in
                            [word for word, count in summary_keywords]
                        ):
                            st.session_state.selected_concept = summary_keywords[0][0]

                        selected_concept = st.session_state.selected_concept

                        st.divider()

                        st.subheader(
                            f"📌 {selected_concept.title()}"
                        )

                        matching_sentences = [
                            sentence
                            for sentence in summary_sentences
                            if selected_concept in sentence.lower()
                        ]

                        if matching_sentences:

                            st.markdown("**Related information from your PDF**")

                            for sentence in matching_sentences[:5]:
                                st.info(sentence)

                        else:
                            st.caption(
                                "No matching explanation was found."
                            )

                        matching_pages = [
                            page["page_number"]
                            for page in selected_page_data
                            if selected_concept in
                            page.get("text", "").lower()
                        ]

                        if matching_pages:

                            st.markdown(
                                "**Found on PDF pages:** "
                                + ", ".join(map(str, matching_pages))
                            )

                        st.caption(
                            "Select another concept above to explore it."
                        )

                    else:

                        st.info("No concepts could be identified.")

                    st.divider()

                    st.subheader("🕸️ Interactive Concept Map")

                    st.caption(
                        "Explore the most frequently mentioned concepts in your document."
                    )

                    if summary_keywords:

                        concept_options = [
                            word for word, count in summary_keywords
                        ]

                        selected_map_concept = st.selectbox(
                            "Select a concept to explore",
                            concept_options,
                            key="concept_map_selector"
                        )

                        
                        # Prepare concept nodes before building the HTML
                        concept_nodes_html = ""

                        for word in concept_options:
                            concept_nodes_html += f"""
                                <div class="concept-map-node">
                                    {html.escape(word.title())}
                                </div>
                            """

                        concept_map_html = f"""
                        <div class="concept-map">

                            <div class="concept-map-center">
                                {html.escape(st.session_state.document_name)}
                            </div>

                            <div class="concept-map-nodes">
                                {concept_nodes_html}
                            </div>

                        </div>
                        """

                        st.html(concept_map_html)


                        st.markdown(f"### 📌 {selected_map_concept.title()}")

                        related = [
                            sentence for sentence in summary_sentences
                            if selected_map_concept in sentence.lower()
                        ]

                        if related:
                            for sentence in related[:5]:
                                st.info(sentence)
                        else:
                            st.caption("No related passages were found.")

                    else:
                        st.info("No concepts are available yet.")
                # ==================================
                # TAB 3 - CHAPTER-WISE
                # ==================================

                with tab3:

                    st.subheader("📚 Explore Your Document by Pages")

                    st.caption(
                        "Until chapter detection is added, content is "
                        "organized into groups of three PDF pages."
                    )

                    page_groups = [
                        selected_page_data[i:i + 3]
                        for i in range(
                            0,
                            len(selected_page_data),
                            3
                        )
                    ]

                    for index, group in enumerate(page_groups):

                        first_page = group[0]["page_number"]
                        last_page = group[-1]["page_number"]

                        with st.expander(
                            f"📖 Section {index + 1} · "
                            f"Pages {first_page}–{last_page}"
                        ):

                            for page in group:

                                page_text = page.get(
                                    "text",
                                    ""
                                ).strip()

                                st.markdown(
                                    f"**Page {page['page_number']}**"
                                )

                                if page_text:

                                    st.write(
                                        page_text[:1100]
                                        + (
                                            "..."
                                            if len(page_text) > 1100
                                            else ""
                                        )
                                    )

                                else:

                                    st.caption(
                                        "No readable text on this page."
                                    )

                                st.divider()

                # ==================================
                # TAB 4 - IMPORTANT POINTS
                # ==================================

                with tab4:

                    st.subheader("⭐ Important Revision Points")

                    st.write(
                        "Review sentences and terms extracted "
                        "from your uploaded document."
                    )

                    if summary_sentences:

                        for index, sentence in enumerate(
                            summary_sentences[:15],
                            start=1
                        ):

                            with st.container(border=True):

                                st.markdown(
                                    f"**Point {index}**"
                                )

                                st.write(sentence)

                    else:

                        st.info(
                            "No readable revision points were found."
                        )

                    st.divider()

                    st.subheader("📌 Important Terms")

                    for word, count in summary_keywords:

                        st.markdown(
                            f"- **{word.title()}** — "
                            f"appears {count} times."
                        )

                # ----------------------------------
                # DOWNLOAD NOTES
                # ----------------------------------

                st.divider()

                st.subheader("📥 Export Your Study Notes")

                download_text = (
                    f"AI StudyMate - {st.session_state.document_name}\n\n"
                    + "\n".join(summary_sentences[:20])
                )

                st.download_button(
                    "⬇️ Download Study Notes (.txt)",
                    data=download_text,
                    file_name="AI_StudyMate_Study_Notes.txt",
                    mime="text/plain",
                    use_container_width=True
                )

# ==========================================
# ANALYTICS DASHBOARD
# ==========================================

elif st.session_state.active_page == "Analytics":

    from collections import Counter
    import re

    st.title("📊 Learning Analytics")
    st.caption(
        "Understand your study activity, explore document insights "
        "and monitor your learning progress."
    )

    st.write("")

    # --------------------------------------
    # CHECK DOCUMENT
    # --------------------------------------

    if not st.session_state.document_processed:

        st.info(
            "Upload and process a PDF to start viewing your learning analytics."
        )

        if st.button("← Go to Home"):
            st.session_state.active_page = "Home"
            st.rerun()

    else:

        pages = st.session_state.extracted_pages
        document_name = st.session_state.document_name

        # --------------------------------------
        # DOCUMENT ANALYSIS
        # --------------------------------------

        full_text = " ".join(
            page.get("text", "") for page in pages
        )

        words = re.findall(r"\b[a-zA-Z]{2,}\b", full_text.lower())

        total_words = len(words)
        total_pages = len(pages)

        stop_words = {
            "the", "and", "for", "are", "was", "were", "with",
            "this", "that", "from", "have", "has", "had",
            "you", "your", "they", "them", "their", "there",
            "what", "when", "where", "which", "will", "would",
            "could", "should", "can", "may", "not", "but",
            "into", "about", "also", "been", "being", "then",
            "than", "these", "those", "such", "some", "more",
            "most", "other", "over", "under", "each", "per",
            "use", "used", "using", "its", "our", "out"
        }

        filtered_words = [
            word for word in words
            if word not in stop_words and len(word) >= 4
        ]

        word_counts = Counter(filtered_words)
        top_terms = word_counts.most_common(8)

        unique_terms = len(set(filtered_words))

        page_word_counts = [
            len(page.get("text", "").split())
            for page in pages
        ]

        # --------------------------------------
        # PAGE HEADER
        # --------------------------------------

        st.markdown(f"### 📘 {document_name}")

        st.caption(
            f"Uploaded on {st.session_state.document_uploaded_at} "
            f"· {total_pages} pages"
        )

        st.divider()

        # --------------------------------------
        # LEARNING OVERVIEW
        # --------------------------------------

        st.subheader("🎯 Learning Overview")

        metric1, metric2, metric3, metric4 = st.columns(4)

        with metric1:
            st.metric(
                "📄 Documents",
                "1"
            )

        with metric2:
            st.metric(
                "📚 Pages Processed",
                total_pages
            )

        with metric3:
            st.metric(
                "📝 Words Extracted",
                f"{total_words:,}"
            )

        with metric4:
            st.metric(
                "💡 Unique Key Terms",
                f"{unique_terms:,}"
            )

        st.caption(
            "These metrics describe your currently uploaded document, "
            "not your overall study history."
        )

        st.divider()

        # --------------------------------------
        # DOCUMENT INSIGHTS
        # --------------------------------------

        st.subheader("📈 Document Insights")

        chart_col, terms_col = st.columns(2, gap="large")

        with chart_col:

            with st.container(border=True):

                st.markdown("#### Words per Page")

                st.caption(
                    "See how much readable text was extracted from each page."
                )

                if page_word_counts:

                    st.bar_chart(
                        {
                            "Words": page_word_counts
                        },
                        height=280
                    )

                else:
                    st.info("No page data available.")

        with terms_col:

            with st.container(border=True):

                st.markdown("#### Frequently Used Terms")

                st.caption(
                    "Terms appearing most frequently in your document."
                )

                if top_terms:

                    max_count = max(
                        count for _, count in top_terms
                    )

                    for term, count in top_terms:

                        st.markdown(
                            f"**{term.title()}**"
                        )

                        st.progress(
                            count / max_count
                        )

                        st.caption(
                            f"Appears {count} times"
                        )

                else:
                    st.info("No readable terms found.")

        st.divider()

        # --------------------------------------
        # STUDY ACTIVITY
        # --------------------------------------

        st.subheader("📅 Your Study Activity")

        activity1, activity2 = st.columns(2, gap="large")

        with activity1:

            with st.container(border=True):

                st.markdown("#### 📄 Document Activity")

                st.markdown("**Current document**")

                st.write(document_name)

                st.markdown("**Upload date**")

                st.write(
                    st.session_state.document_uploaded_at
                )

                st.markdown("**Processing status**")

                st.success("Document processed successfully")

        with activity2:

            with st.container(border=True):

                st.markdown("#### 🧠 Study Tools Activity")

                quiz_preferences = st.session_state.get(
                    "quiz_preferences"
                )

                flashcard_preferences = st.session_state.get(
                    "flashcard_preferences"
                )

                if quiz_preferences:

                    st.markdown("**Quiz preferences saved**")

                    st.write(
                        f"{quiz_preferences['question_count']} questions "
                        f"· {quiz_preferences['difficulty']} difficulty"
                    )

                else:

                    st.caption("No quiz preferences saved yet.")

                st.divider()

                if flashcard_preferences:

                    st.markdown("**Flashcard preferences saved**")

                    st.write(
                        f"{flashcard_preferences['card_count']} flashcards"
                    )

                else:

                    st.caption("No flashcard preferences saved yet.")

        st.divider()

        # --------------------------------------
        # PERFORMANCE TRACKING
        # --------------------------------------

        st.subheader("🏆 Learning Performance")

        quiz_attempts = st.session_state.get(
            "quiz_attempts", []
        )

        total_attempts = len(quiz_attempts)

        if total_attempts > 0:

            scores = [
                attempt["score"]
                for attempt in quiz_attempts
                if isinstance(attempt, dict)
                and isinstance(attempt.get("score"), (int, float))
            ]

            performance1, performance2, performance3 = st.columns(3)

            with performance1:
                st.metric(
                    "Quizzes Completed",
                    total_attempts
                )

            with performance2:
                st.metric(
                    "Average Score",
                    f"{sum(scores) / len(scores):.1f}%"
                    if scores else "—"
                )

            with performance3:
                st.metric(
                    "Best Score",
                    f"{max(scores):.1f}%"
                    if scores else "—"
                )

        else:

            with st.container(border=True):

                st.markdown("### 🎯 Your performance journey starts here!")

                st.write(
                    "Complete your first quiz to start tracking "
                    "your scores and learning performance."
                )

                if st.button(
                    "Start a Quiz →",
                    type="primary",
                    use_container_width=True,
                    key="analytics_start_quiz"
                ):

                    st.session_state.active_page = "Study Tools"
                    st.rerun()

        st.divider()

       
        # --------------------------------------
        # QUICK ACTIONS
        # --------------------------------------

        st.subheader("⚡ Continue Learning")

        action1, action2, action3 = st.columns(3)

        with action1:
            if st.button(
                "💬 AI Assistant",
                use_container_width=True,
                key="analytics_ai_assistant"
            ):
                st.session_state.active_page = "AI Assistant"
                st.rerun()

        with action2:
            if st.button(
                "📚 Study Tools",
                use_container_width=True,
                key="analytics_study_tools"
            ):
                st.session_state.active_page = "Study Tools"
                st.rerun()

        with action3:
            if st.button(
                "📄 Smart Summary",
                use_container_width=True,
                key="analytics_smart_summary"
            ):
                st.session_state.active_page = "Smart Summary"
                st.rerun()
