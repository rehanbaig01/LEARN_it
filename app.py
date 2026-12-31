
import streamlit as st
import fitz
import time
import os
import json
from datetime import datetime, date
from collections import defaultdict

# Optional AI integration
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Hijdz Study",
    page_icon="H",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# --------------------------------------------------
# DESIGN / CSS
# --------------------------------------------------

st.markdown("""
<style>
    :root {
        --background: #101114;
        --card: #1D1E23;
        --text: #F5F3EF;
        --muted: #A5A3A0;
        --gold: #C9AD7C;
        --border: #39393D;
    }

    .stApp {
        background-color: var(--background);
        color: var(--text);
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    h1, h2, h3, p, label {
        color: var(--text);
    }

    .brand {
        color: var(--gold);
        text-align: center;
        letter-spacing: 5px;
        font-size: 14px;
        margin-top: 15px;
        margin-bottom: 50px;
    }

    .main-heading {
        text-align: center;
        font-size: clamp(32px, 5vw, 48px);
        font-weight: 700;
        color: var(--text);
        margin: 35px 0 45px 0;
    }

    .section-label {
        color: var(--gold);
        letter-spacing: 3px;
        font-size: 12px;
        font-weight: 600;
    }

    .weekly-card {
        background: var(--card);
        border: 1px solid #8D7957;
        border-radius: 22px;
        padding: 30px 18px;
        text-align: center;
        margin-top: 45px;
    }

    .weekly-heading {
        color: var(--text);
        font-size: 28px;
        font-weight: 600;
        margin: 22px 0;
    }

    .muted {
        color: var(--muted);
        font-size: 14px;
    }

    div.stButton > button {
        background: var(--card);
        color: var(--text);
        border: 1px solid var(--border);
        border-radius: 20px;
        min-height: 100px;
        width: 100%;
        font-size: 24px;
        font-weight: 600;
        transition: 0.25s ease;
    }

    div.stButton > button:hover {
        border: 1px solid var(--gold);
        color: var(--gold);
        background: #24252A;
    }

    div[data-testid="stMetric"] {
        background: var(--card);
        border: 1px solid var(--border);
        padding: 18px;
        border-radius: 16px;
    }

    div[data-testid="stMetricValue"] {
        color: var(--gold);
    }

    .subject-card {
        background: var(--card);
        border: 1px solid var(--border);
        padding: 18px;
        border-radius: 16px;
        margin-bottom: 10px;
    }

    .stTextInput input,
    .stTextArea textarea,
    .stSelectbox div[data-baseweb="select"] {
        background-color: var(--card);
        color: var(--text);
        border-radius: 10px;
    }

    hr {
        border-color: var(--border);
    }

    footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# PROFILES AND SUBJECTS
# --------------------------------------------------

SUBJECTS = {
    "Syma": [
        "Power Electronics",
        "Analog and Digital Electronics",
        "Object Oriented Programming",
        "Environmental Science",
        "Operations Research (OE-I)",
        "Engineering Economics (OE-II)"
    ],

    "Rehan": [
        "Power Electronics",
        "Analog and Digital Electronics",
        "Object Oriented Programming",
        "Environmental Science",
        "Operations Research (OE-I)",
        "Engineering Economics (OE-II)"
    ],

    "Sabeela": [
        "Environmental Science",
        "Data Mining",
        "Computer Organization & Architecture",
        "Operating System",
        "Essence of Indian Traditional Knowledge",
        "Operations Research (OEC-1)",
        "Economics (OEC-2)",
        "Mathematical Foundation for Data Science"
    ]
}

BRANCHES = {
    "Syma": "Electrical and Computer",
    "Rehan": "Electrical and Computer",
    "Sabeela": "CS-DS"
}


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

defaults = {
    "profile": None,
    "page": "Dashboard",
    "selected_subject": None,
    "documents": {},
    "flashcards": {},
    "study_seconds": {},
    "timer_start": None,
    "timer_subject": None,
    "timer_running": False,
    "chat_history": [],
    "quiz_questions": [],
    "quiz_answers": {},
    "quiz_score": None,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------------------------
# AI CLIENT
# --------------------------------------------------

def get_ai_client():
    if OpenAI is None:
        return None

    api_key = os.getenv("OPENAI_API_KEY", "")

    try:
        api_key = st.secrets.get("OPENAI_API_KEY", api_key)
    except Exception:
        pass

    if not api_key:
        return None

    return OpenAI(api_key=api_key)


def ask_ai(prompt, context=""):
    client = get_ai_client()

    if client is None:
        return (
            "AI is not connected yet. Add your OpenAI API key "
            "to Streamlit Secrets to activate this feature."
        )

    try:
        response = client.responses.create(
            model="gpt-4.1-mini",
            instructions=(
                "You are a helpful university study assistant. "
                "Use the uploaded study material as the main source. "
                "If the answer is not present in the material, "
                "clearly say so instead of inventing information. "
                "Explain concepts in simple student-friendly language."
            ),
            input=(
                "STUDY MATERIAL:\n"
                + context[:50000]
                + "\n\nSTUDENT QUESTION:\n"
                + prompt
            )
        )
        return response.output_text

    except Exception as error:
        return f"AI error: {error}"


# --------------------------------------------------
# DOCUMENT FUNCTIONS
# --------------------------------------------------

def get_document_key(profile, subject):
    return f"{profile}::{subject}"


def extract_pdf(uploaded_file):
    pdf = fitz.open(stream=uploaded_file.getvalue(), filetype="pdf")

    pages = []

    for page_number, page in enumerate(pdf, start=1):
        text = page.get_text()
        if text.strip():
            pages.append(
                f"[Page {page_number}]\n{text}"
            )

    return "\n\n".join(pages)


def get_subject_documents(profile, subject):
    key = get_document_key(profile, subject)
    return st.session_state.documents.get(key, [])


def get_subject_context(profile, subject):
    documents = get_subject_documents(profile, subject)

    if not documents:
        return ""

    return "\n\n".join(
        f"DOCUMENT: {doc['name']}\n{doc['text']}"
        for doc in documents
    )


# --------------------------------------------------
# PROFILE SELECTION SCREEN
# --------------------------------------------------

if st.session_state.profile is None:

    st.markdown(
        '<div class="brand">PERSONAL LEARNING SPACE</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="main-heading">Who\'s studying today?</div>',
        unsafe_allow_html=True
    )

    # Directly click a name. No Continue button.
    for person in ["Syma", "Sabeela", "Rehan"]:

        if st.button(
            person,
            key=f"choose_{person}",
            use_container_width=True
        ):
            st.session_state.profile = person
            st.session_state.page = "Dashboard"
            st.rerun()

    # Weekly highlight is at the bottom.
    st.markdown("""
        <div class="weekly-card">
            <div class="section-label">WEEKLY HIGHLIGHT</div>
            <div class="weekly-heading">
                Who studied the most this week?
            </div>
            <div class="muted">
                Your first weekly results will appear here.
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.stop()


# --------------------------------------------------
# CURRENT PROFILE
# --------------------------------------------------

profile = st.session_state.profile
subjects = SUBJECTS[profile]
branch = BRANCHES[profile]


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:

    st.markdown("## Hijdz Study")
    st.caption(f"{profile} · {branch} · Semester 4")

    st.divider()

    pages = [
        "Dashboard",
        "My Subjects",
        "Upload Notes",
        "AI Chat",
        "AI Summarizer",
        "Flashcards",
        "Quiz Generator",
        "My Progress"
    ]

    selected_page = st.radio(
        "Navigation",
        pages,
        index=pages.index(st.session_state.page)
        if st.session_state.page in pages else 0
    )

    st.session_state.page = selected_page

    st.divider()

    if st.button("Switch Profile", use_container_width=True):
        st.session_state.profile = None
        st.session_state.page = "Dashboard"
        st.session_state.selected_subject = None
        st.rerun()


# --------------------------------------------------
# TOP HEADER
# --------------------------------------------------

st.markdown(
    '<div class="brand">HIJDZ STUDY</div>',
    unsafe_allow_html=True
)

st.caption(f"{branch} · Semester 4")


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if st.session_state.page == "Dashboard":

    st.title(f"Hey {profile}!")

    st.subheader("What are you going to conquer today?")

    st.divider()

    st.markdown("### Your study tools")

    tool_columns = st.columns(2)

    tools = [
        ("AI Chat", "Ask questions from your notes."),
        ("Upload Notes", "Upload and organise your PDFs."),
        ("AI Summarizer", "Turn long notes into summaries."),
        ("Flashcards", "Practise important concepts."),
        ("Quiz Generator", "Test your understanding."),
        ("My Progress", "View your study progress.")
    ]

    for index, (tool, description) in enumerate(tools):
        with tool_columns[index % 2]:
            st.markdown(f"#### {tool}")
            st.caption(description)

            if st.button(
                f"Open {tool}",
                key=f"dashboard_{tool}",
                use_container_width=True
            ):
                st.session_state.page = tool
                st.rerun()

    st.divider()

    st.markdown("### Your subjects")

    for subject in subjects:
        if st.button(
            subject,
            key=f"dashboard_subject_{subject}",
            use_container_width=True
        ):
            st.session_state.selected_subject = subject
            st.session_state.page = "Subject"
            st.rerun()


# --------------------------------------------------
# SUBJECT LIST
# --------------------------------------------------

elif st.session_state.page == "My Subjects":

    st.title("My Subjects")
    st.caption("Your Semester 4 subjects")

    for subject in subjects:

        document_count = len(
            get_subject_documents(profile, subject)
        )

        st.markdown(
            f"""
            <div class="subject-card">
                <b>{subject}</b><br>
                <span class="muted">
                    {document_count} uploaded document(s)
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button(
            f"Open {subject}",
            key=f"open_subject_{subject}"
        ):
            st.session_state.selected_subject = subject
            st.session_state.page = "Subject"
            st.rerun()


# --------------------------------------------------
# SUBJECT DETAIL PAGE
# --------------------------------------------------

elif st.session_state.page == "Subject":

    subject = st.session_state.selected_subject

    if subject not in subjects:
        st.warning("Please select a subject.")
        st.session_state.page = "My Subjects"
        st.rerun()

    st.title(subject)

    st.caption(f"{profile} · Semester 4")

    st.divider()

    st.markdown("### Upload a PDF")

    uploaded_files = st.file_uploader(
        "Choose your notes or textbook PDF",
        type=["pdf"],
        accept_multiple_files=True,
        key=f"subject_upload_{profile}_{subject}"
    )

    if uploaded_files:

        key = get_document_key(profile, subject)

        if key not in st.session_state.documents:
            st.session_state.documents[key] = []

        for uploaded_file in uploaded_files:

            existing_names = [
                doc["name"]
                for doc in st.session_state.documents[key]
            ]

            if uploaded_file.name not in existing_names:

                with st.spinner(
                    f"Reading {uploaded_file.name}..."
                ):
                    extracted_text = extract_pdf(uploaded_file)

                st.session_state.documents[key].append({
                    "name": uploaded_file.name,
                    "text": extracted_text,
                    "uploaded_at": datetime.now().isoformat()
                })

                st.success(
                    f"{uploaded_file.name} uploaded successfully."
                )

    st.divider()

    st.markdown("### Your documents")

    documents = get_subject_documents(profile, subject)

    if not documents:
        st.info("No documents uploaded yet.")

    for index, document in enumerate(documents):

        with st.expander(document["name"]):
            st.caption(
                f"{len(document['text'])} characters extracted"
            )

            st.text_area(
                "Extracted text",
                document["text"],
                height=200,
                key=f"doc_text_{profile}_{subject}_{index}"
            )

            if st.button(
                "Delete document",
                key=f"delete_doc_{profile}_{subject}_{index}"
            ):
                key = get_document_key(profile, subject)
                st.session_state.documents[key].pop(index)
                st.rerun()


# --------------------------------------------------
# GLOBAL PDF UPLOAD
# --------------------------------------------------

elif st.session_state.page == "Upload Notes":

    st.title("Upload Notes")

    subject = st.selectbox(
        "Select subject",
        subjects
    )

    uploaded_files = st.file_uploader(
        "Upload PDF files",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.button("Save Notes"):

        if not uploaded_files:
            st.warning("Please select at least one PDF.")
        else:

            key = get_document_key(profile, subject)

            if key not in st.session_state.documents:
                st.session_state.documents[key] = []

            for uploaded_file in uploaded_files:

                existing_names = [
                    doc["name"]
                    for doc in st.session_state.documents[key]
                ]

                if uploaded_file.name not in existing_names:

                    with st.spinner(
                        f"Processing {uploaded_file.name}..."
                    ):
                        text = extract_pdf(uploaded_file)

                    st.session_state.documents[key].append({
                        "name": uploaded_file.name,
                        "text": text,
                        "uploaded_at": datetime.now().isoformat()
                    })

            st.success("Your notes have been added.")


# --------------------------------------------------
# AI CHAT
# --------------------------------------------------

elif st.session_state.page == "AI Chat":

    st.title("AI Study Assistant")

    subject = st.selectbox(
        "Choose subject",
        subjects,
        key="chat_subject"
    )

    context = get_subject_context(profile, subject)

    if not context:
        st.info(
            "Upload a PDF for this subject first "
            "to let the AI use your notes."
        )

    question = st.text_area(
        "Ask your question",
        placeholder="Explain this topic in simple words..."
    )

    if st.button("Ask AI"):

        if not question.strip():
            st.warning("Enter a question first.")

        else:
            with st.spinner("Thinking..."):
                answer = ask_ai(question, context)

            st.markdown("### Answer")
            st.write(answer)

            st.session_state.chat_history.append({
                "subject": subject,
                "question": question,
                "answer": answer
            })

    if st.session_state.chat_history:

        st.divider()
        st.markdown("### Previous questions")

        for item in reversed(st.session_state.chat_history):
            if item["subject"] == subject:
                with st.expander(item["question"]):
                    st.write(item["answer"])


# --------------------------------------------------
# AI SUMMARIZER
# --------------------------------------------------

elif st.session_state.page == "AI Summarizer":

    st.title("AI Summarizer")

    subject = st.selectbox(
        "Choose subject",
        subjects,
        key="summary_subject"
    )

    context = get_subject_context(profile, subject)

    if not context:
        st.info("Upload notes for this subject first.")

    else:

        summary_type = st.selectbox(
            "Summary style",
            [
                "Short summary",
                "Detailed notes",
                "Exam preparation notes",
                "Important definitions and formulas"
            ]
        )

        if st.button("Generate Summary"):

            prompt = (
                f"Create {summary_type} from the uploaded material. "
                "Keep the information accurate and organised."
            )

            with st.spinner("Preparing your summary..."):
                result = ask_ai(prompt, context)

            st.markdown("### Your Summary")
            st.write(result)


# --------------------------------------------------
# FLASHCARDS
# --------------------------------------------------

elif st.session_state.page == "Flashcards":

    st.title("Flashcards")

    subject = st.selectbox(
        "Choose subject",
        subjects,
        key="flashcard_subject"
    )

    key = get_document_key(profile, subject)

    if key not in st.session_state.flashcards:
        st.session_state.flashcards[key] = []

    with st.form("create_flashcard"):

        question = st.text_input("Question")
        answer = st.text_area("Answer")

        submitted = st.form_submit_button("Add Flashcard")

        if submitted:

            if question.strip() and answer.strip():

                st.session_state.flashcards[key].append({
                    "question": question,
                    "answer": answer
                })

                st.success("Flashcard added.")

            else:
                st.warning("Fill in both fields.")

    st.divider()

    cards = st.session_state.flashcards[key]

    if not cards:
        st.info("You haven't created any flashcards yet.")

    for index, card in enumerate(cards):

        with st.expander(
            f"Card {index + 1}: {card['question']}"
        ):
            st.write(card["answer"])

            if st.button(
                "Delete",
                key=f"delete_flashcard_{index}"
            ):
                cards.pop(index)
                st.rerun()


# --------------------------------------------------
# QUIZ GENERATOR
# --------------------------------------------------

elif st.session_state.page == "Quiz Generator":

    st.title("Quiz Generator")

    subject = st.selectbox(
        "Choose subject",
        subjects,
        key="quiz_subject"
    )

    context = get_subject_context(profile, subject)

    if not context:
        st.info("Upload a PDF for this subject first.")

    else:

        number = st.selectbox(
            "Number of questions",
            [5, 10, 15]
        )

        if st.button("Generate Quiz"):

            prompt = f"""
            Create {number} multiple-choice questions from the
            provided study material.

            Return ONLY valid JSON in this format:
            {{
              "questions": [
                {{
                  "question": "Question text",
                  "options": [
                    "Option A",
                    "Option B",
                    "Option C",
                    "Option D"
                  ],
                  "answer": 0,
                  "explanation": "Short explanation"
                }}
              ]
            }}

            The answer must be the zero-based index of the
            correct option. Do not use outside information.
            """

            with st.spinner("Generating your quiz..."):

                response = ask_ai(prompt, context)

                try:
                    start = response.find("{")
                    end = response.rfind("}") + 1

                    quiz_data = json.loads(response[start:end])

                    st.session_state.quiz_questions = (
                        quiz_data["questions"]
                    )
                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_score = None

                except Exception:
                    st.error(
                        "Could not create the quiz. "
                        "Please try again."
                    )

        if st.session_state.quiz_questions:

            st.divider()
            st.markdown("### Your Quiz")

            for index, item in enumerate(
                st.session_state.quiz_questions
            ):

                st.markdown(
                    f"**Q{index + 1}. {item['question']}**"
                )

                selected = st.radio(
                    "Choose your answer",
                    item["options"],
                    index=None,
                    key=f"quiz_answer_{index}"
                )

                if selected is not None:
                    st.session_state.quiz_answers[index] = (
                        item["options"].index(selected)
                    )

            if st.button("Submit Quiz"):

                score = 0

                for index, item in enumerate(
                    st.session_state.quiz_questions
                ):

                    if (
                        st.session_state.quiz_answers.get(index)
                        == item["answer"]
                    ):
                        score += 1

                st.session_state.quiz_score = score

            if st.session_state.quiz_score is not None:

                st.success(
                    f"Your score: "
                    f"{st.session_state.quiz_score}/"
                    f"{len(st.session_state.quiz_questions)}"
                )

                for index, item in enumerate(
                    st.session_state.quiz_questions
                ):

                    st.markdown(
                        f"**Q{index + 1}:** {item['question']}"
                    )

                    st.write(
                        "Correct answer: "
                        + item["options"][item["answer"]]
                    )

                    st.caption(item["explanation"])


# --------------------------------------------------
# STUDY TIMER AND PROGRESS
# --------------------------------------------------

elif st.session_state.page == "My Progress":

    st.title("My Progress")

    st.caption("Your personal study activity")

    subject = st.selectbox(
        "Choose study subject",
        subjects,
        key="timer_subject_select"
    )

    key = get_document_key(profile, subject)

    if key not in st.session_state.study_seconds:
        st.session_state.study_seconds[key] = 0

    if st.session_state.timer_running:

        elapsed = int(
            time.time() - st.session_state.timer_start
        )

        current_seconds = elapsed

        st.info(
            f"Timer running: "
            f"{current_seconds // 60} minutes "
            f"{current_seconds % 60} seconds"
        )

        if st.button("Stop Study Timer"):

            old_key = st.session_state.timer_subject

            st.session_state.study_seconds[old_key] = (
                st.session_state.study_seconds.get(old_key, 0)
                + elapsed
            )

            st.session_state.timer_running = False
            st.session_state.timer_start = None
            st.session_state.timer_subject = None

            st.success("Study session saved.")
            st.rerun()

    else:

        if st.button("Start Study Timer"):

            st.session_state.timer_start = time.time()
            st.session_state.timer_subject = key
            st.session_state.timer_running = True
            st.rerun()

    st.divider()

    total_seconds = sum(
        st.session_state.study_seconds.values()
    )

    total_minutes = total_seconds // 60

    st.markdown("### Your study statistics")

    col1, col2 = st.columns(2)

    col1.metric("Total study time", f"{total_minutes} min")

    total_documents = sum(
        len(get_subject_documents(profile, s))
        for s in subjects
    )

    col2.metric("Uploaded PDFs", total_documents)

    st.divider()

    st.markdown("### Subject-wise study time")

    for subject_name in subjects:

        subject_key = get_document_key(profile, subject_name)

        seconds = st.session_state.study_seconds.get(
            subject_key, 0
        )

        st.write(subject_name)
        st.progress(min(seconds / 3600, 1.0))
        st.caption(f"{seconds // 60} minutes")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "HIJDZ STUDY · PERSONAL LEARNING SPACE"
)
