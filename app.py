
import streamlit as st
import fitz
import time
from datetime import datetime

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="Hijdz Study",
    page_icon="",
    layout="wide"
)

# ---------------- PROFILES AND SUBJECTS ----------------

PROFILES = {
    "Sabeela": {
        "branch": "CS-DS",
        "subjects": [
            "Environmental Science",
            "Data Mining",
            "Computer Organization & Architecture",
            "Operating System",
            "Essence of Indian Traditional Knowledge",
            "Operations Research (OEC-1)",
            "Economics (OEC-2)",
            "Mathematical Foundation for Data Science"
        ]
    },
    "Syma": {
        "branch": "Electrical and Computer",
        "subjects": [
            "Power Electronics",
            "Analog and Digital Electronics",
            "Object Oriented Programming",
            "Environmental Science",
            "Operations Research (OE-I)",
            "Engineering Economics (OE-II)"
        ]
    },
    "Rehan": {
        "branch": "Electrical and Computer",
        "subjects": [
            "Power Electronics",
            "Analog and Digital Electronics",
            "Object Oriented Programming",
            "Environmental Science",
            "Operations Research (OE-I)",
            "Engineering Economics (OE-II)"
        ]
    }
}

# ---------------- SESSION DATA ----------------

if "profile" not in st.session_state:
    st.session_state.profile = None

if "documents" not in st.session_state:
    st.session_state.documents = {}

if "study_minutes" not in st.session_state:
    st.session_state.study_minutes = {
        "Syma": 0,
        "Sabeela": 0,
        "Rehan": 0
    }

if "timer_start" not in st.session_state:
    st.session_state.timer_start = None

if "messages" not in st.session_state:
    st.session_state.messages = []

if "page" not in st.session_state:
    st.session_state.page = "Home"

# ---------------- PREMIUM STYLING ----------------

st.markdown("""
<style>

.stApp {
    background: #101114;
    color: #F5F3EF;
}

[data-testid="stSidebar"] {
    background: #18191D;
    border-right: 1px solid #303034;
}

.main-title {
    font-size: 42px;
    font-weight: 650;
    letter-spacing: -1.5px;
    color: #F5F3EF;
}

.subtitle {
    color: #B6A17C;
    font-size: 12px;
    letter-spacing: 2px;
}

.profile-card {
    background: #1B1C20;
    border: 1px solid #36363A;
    border-radius: 14px;
    padding: 25px 10px;
    text-align: center;
    font-size: 19px;
    font-weight: 600;
    margin-bottom: 12px;
}

.feature-card {
    background: #1B1C20;
    border: 1px solid #34343A;
    border-radius: 13px;
    padding: 20px;
    min-height: 125px;
    margin-bottom: 12px;
}

.feature-card:hover {
    border-color: #B6A17C;
}

.gold {
    color: #C9AD7C;
}

[data-testid="stMetric"] {
    background: #1B1C20;
    padding: 15px;
    border: 1px solid #34343A;
    border-radius: 12px;
}

.stButton > button {
    background: #24252A;
    color: #F5F3EF;
    border: 1px solid #414146;
    border-radius: 9px;
    min-height: 42px;
}

.stButton > button:hover {
    border-color: #C9AD7C;
    color: white;
}

@keyframes fadein {
    from {opacity: 0; transform: translateY(12px);}
    to {opacity: 1; transform: translateY(0);}
}

.animated {
    animation: fadein 1s ease-out;
}

</style>
""", unsafe_allow_html=True)


# ---------------- OPENING SCREEN ----------------

if st.session_state.profile is None:

    st.write("")
    st.write("")

    st.markdown("""
    <div class="animated" style="text-align:center;">
        <div class="main-title">Hijdz Study</div>
        <div class="subtitle">PERSONAL LEARNING SPACE</div>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.divider()
    st.write("")

    st.markdown("""
    <h2 style="text-align:center;">
    Who's studying today?
    </h2>
    <p style="text-align:center;color:#929096;
    letter-spacing:2px;font-size:11px;">
    SELECT YOUR PROFILE
    </p>
    """, unsafe_allow_html=True)

    # Weekly highlight
    st.write("")
    ranking = sorted(
        st.session_state.study_minutes.items(),
        key=lambda x: x[1],
        reverse=True
    )

    winner = ranking[0]

    st.markdown("""
    <div style="background:#1B1C20;
    border:1px solid #8D7650;
    border-radius:13px;padding:17px;
    text-align:center;">
    <div style="color:#C9AD7C;font-size:11px;
    letter-spacing:2px;">WEEKLY HIGHLIGHT</div>
    <h3 style="margin:8px 0;color:#F5F3EF;">
    Who studied the most this week?
    </h3>
    </div>
    """, unsafe_allow_html=True)

    if winner[1] > 0:
        st.success(
            f"{winner[0]} is currently leading "
            f"with {winner[1]} tracked minutes!"
        )
    else:
        st.caption("Your first weekly results will appear here.")

    st.write("")

    c1, c2, c3 = st.columns(3)

    for col, name in zip(
        [c1, c2, c3],
        ["Syma", "Sabeela", "Rehan"]
    ):
        with col:
            st.markdown(
                f'<div class="profile-card">{name}</div>',
                unsafe_allow_html=True
            )

            if st.button(
                "Continue",
                key="profile_" + name,
                use_container_width=True
            ):
                st.session_state.profile = name
                st.session_state.page = "Home"
                st.rerun()


# ---------------- PERSONAL DASHBOARD ----------------

else:

    name = st.session_state.profile
    branch = PROFILES[name]["branch"]
    subjects = PROFILES[name]["subjects"]

    # Sidebar
    st.sidebar.markdown("## Hijdz Study")
    st.sidebar.caption("PERSONAL LEARNING SPACE")
    st.sidebar.divider()

    st.sidebar.write("PROFILE")
    st.sidebar.markdown(f"### {name}")
    st.sidebar.caption(f"{branch} · Semester 4")

    page = st.sidebar.radio(
        "YOUR WORKSPACE",
        [
            "Home",
            "AI Chat",
            "Upload Notes",
            "My Subjects",
            "AI Summarizer",
            "Flashcards",
            "Quiz Generator",
            "My Progress"
        ],
        key="navigation"
    )

    st.sidebar.divider()

    # Three-dot menu
    with st.sidebar.popover("More options"):
        st.write("ACCOUNT")
        if st.button("Switch profile"):
            st.session_state.profile = None
            st.rerun()

        st.write("STUDY")
        st.write("Your personal workspace")
        st.caption("Hijdz Study · Semester 4")

    # ---------------- HOME ----------------

    if page == "Home":

        st.markdown(
            f'<div class="main-title">Hey {name}!</div>',
            unsafe_allow_html=True
        )

        st.markdown("""
        <h3 style="color:#C9AD7C;">
        What are you going to conquer today?
        </h3>
        """, unsafe_allow_html=True)

        st.markdown(
            f'<div class="subtitle">{branch.upper()} · SEMESTER 4</div>',
            unsafe_allow_html=True
        )

        st.write("")
        st.subheader("Your study tools")

        tools = [
            ("AI Chat", "Ask questions and understand concepts."),
            ("Upload Notes", "Save PDFs in your subject library."),
            ("AI Summarizer", "Turn long notes into concise summaries."),
            ("Flashcards", "Prepare for quick revision."),
            ("Quiz Generator", "Test your knowledge."),
            ("My Progress", "Track your study sessions.")
        ]

        a, b = st.columns(2)

        for i, (title, description) in enumerate(tools):
            with [a, b][i % 2]:
                st.markdown(
                    f"""
                    <div class="feature-card">
                    <div style="font-size:18px;
                    font-weight:600;color:#F5F3EF;">
                    {title}</div>
                    <div style="color:#929096;
                    font-size:13px;margin-top:10px;">
                    {description}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        st.write("")
        st.subheader("Your subjects")

        for subject in subjects:
            if st.button(
                subject,
                key="home_" + subject,
                use_container_width=True
            ):
                st.session_state.selected_subject = subject
                st.session_state.page = "Subject"
                st.rerun()

    # ---------------- SUBJECT LIBRARY ----------------

    elif page == "My Subjects" or page == "Subject":

        st.title("My Subjects")
        st.caption(f"{branch} · Semester 4")

        for subject in subjects:

            docs = st.session_state.documents.get(
                (name, subject), []
            )

            with st.expander(
                f"{subject} · {len(docs)} documents"
            ):

                uploaded = st.file_uploader(
                    "Upload PDF",
                    type=["pdf"],
                    key="upload_" + subject
                )

                if uploaded:
                    data = uploaded.getvalue()

                    try:
                        pdf = fitz.open(
                            stream=data,
                            filetype="pdf"
                        )

                        text = "\n".join(
                            page.get_text()
                            for page in pdf
                        )

                        pdf.close()

                        if not any(
                            d["filename"] == uploaded.name
                            for d in docs
                        ):
                            docs.append({
                                "filename": uploaded.name,
                                "text": text
                            })

                        st.session_state.documents[
                            (name, subject)
                        ] = docs

                        st.success("Document added to this subject.")

                    except Exception:
                        st.error("Could not read this PDF.")

                for doc in docs:
                    st.write("PDF: " + doc["filename"])

                    if st.button(
                        "View extracted text",
                        key="view_" + subject + doc["filename"]
                    ):
                        st.text_area(
                            "PDF content",
                            doc["text"][:12000],
                            height=200
                        )

                if docs:
                    st.caption(
                        "These documents are available in this "
                        "current app session."
                    )

    # ---------------- UPLOAD NOTES ----------------

    elif page == "Upload Notes":

        st.title("Upload Notes")
        st.caption("Organise your study material by subject.")

        selected = st.selectbox(
            "Choose subject",
            subjects
        )

        uploaded = st.file_uploader(
            "Choose PDF from your device",
            type=["pdf"]
        )

        if uploaded and st.button("Save to subject"):

            try:
                pdf = fitz.open(
                    stream=uploaded.getvalue(),
                    filetype="pdf"
                )

                content = "\n".join(
                    p.get_text() for p in pdf
                )

                pdf.close()

                key = (name, selected)

                if key not in st.session_state.documents:
                    st.session_state.documents[key] = []

                st.session_state.documents[key].append({
                    "filename": uploaded.name,
                    "text": content
                })

                st.success(
                    f"Saved to {selected} successfully!"
                )

            except Exception:
                st.error("Unable to read this PDF.")

        st.info(
            "For WhatsApp PDFs, first save the file to "
            "your iPhone Files app, then upload it here."
        )

    # ---------------- AI CHAT ----------------

    elif page == "AI Chat":

        st.title("AI Chat")
        st.caption("Your personal study assistant")

        st.info(
            "The AI API has not been connected yet. "
            "This is the chat interface."
        )

        question = st.chat_input("Ask a study question...")

        if question:
            st.write("You:", question)
            st.write(
                "AI answers will appear here after "
                "we connect the AI model."
            )

    # ---------------- SUMMARIZER ----------------

    elif page == "AI Summarizer":

        st.title("AI Summarizer")

        subject = st.selectbox(
            "Select subject",
            subjects,
            key="summary_subject"
        )

        notes = st.text_area(
            "Paste your notes here",
            height=200
        )

        if st.button("Generate summary"):
            st.info("AI API connection required for summarisation.")

    # ---------------- FLASHCARDS ----------------

    elif page == "Flashcards":

        st.title("Flashcards")

        subject = st.selectbox(
            "Choose subject",
            subjects,
            key="flash_subject"
        )

        st.write("Create revision cards from your study material.")

        question = st.text_input("Question / Front of card")
        answer = st.text_input("Answer / Back of card")

        if "cards" not in st.session_state:
            st.session_state.cards = {}

        if st.button("Add flashcard"):

            if question and answer:
                key = (name, subject)

                if key not in st.session_state.cards:
                    st.session_state.cards[key] = []

                st.session_state.cards[key].append(
                    (question, answer)
                )

                st.success("Flashcard added!")

        for q, ans in st.session_state.cards.get(
            (name, subject), []
        ):
            with st.expander(q):
                st.write(ans)

    # ---------------- QUIZ ----------------

    elif page == "Quiz Generator":

        st.title("Quiz Generator")

        subject = st.selectbox(
            "Select subject",
            subjects,
            key="quiz_subject"
        )

        st.write("Generate practice MCQs from your notes.")

        if st.button("Generate quiz"):
            st.info(
                "AI quiz generation will be connected next."
            )

    # ---------------- PROGRESS ----------------

    elif page == "My Progress":

        st.title("My Progress")
        st.caption("Your personal study statistics")

        minutes = st.session_state.study_minutes[name]

        st.metric("Tracked study time", f"{minutes} minutes")

        st.divider()

        if st.session_state.timer_start is None:

            if st.button("Start studying"):
                st.session_state.timer_start = time.time()
                st.rerun()

        else:

            elapsed = int(
                (time.time() - st.session_state.timer_start) / 60
            )

            st.metric("Current session", f"{elapsed} minutes")

            if st.button("Finish study session"):

                total = max(
                    1,
                    int(
                        (time.time() -
                         st.session_state.timer_start) / 60
                    )
                )

                st.session_state.study_minutes[name] += total
                st.session_state.timer_start = None
                st.rerun()

        st.divider()
        st.subheader("Weekly leaderboard")

        ranking = sorted(
            st.session_state.study_minutes.items(),
            key=lambda x: x[1],
            reverse=True
        )

        for rank, (person, total) in enumerate(
            ranking, start=1
        ):
            st.write(
                f"{rank}. {person} — {total} minutes"
            )

        st.caption(
            "Current prototype rankings are session-based, "
            "not shared between devices."
        )
