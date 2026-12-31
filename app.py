
import streamlit as st
import streamlit.components.v1 as components
import fitz
import time
import os
import json
import uuid
from datetime import datetime, date, timedelta

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

try:
    from supabase import create_client
except ImportError:
    create_client = None

try:
    from streamlit_autorefresh import st_autorefresh
except ImportError:
    st_autorefresh = None


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="Hijdz Study",
    page_icon="H",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =========================================================
# DESIGN AND ANIMATION
# =========================================================

st.markdown("""
<style>
:root {
    --bg: #101114;
    --card: #1D1E23;
    --text: #F5F3EF;
    --muted: #A5A3A0;
    --gold: #C9AD7C;
    --border: #39393D;
}

.stApp {
    background: var(--bg);
    color: var(--text);
}

@keyframes slideUpFade {
    from {
        opacity: 0;
        transform: translateY(26px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.main .block-container {
    animation: slideUpFade 0.75s ease-out both;
}

.brand {
    text-align: center;
    color: var(--gold);
    letter-spacing: 5px;
    font-size: 13px;
    margin-top: 10px;
    margin-bottom: 32px;
}

.app-title {
    text-align: center;
    color: var(--text);
    font-size: 43px;
    font-weight: 750;
    margin-top: 25px;
    margin-bottom: 12px;
}

.main-heading {
    text-align: center;
    color: var(--text);
    font-size: 37px;
    font-weight: 700;
    margin: 35px 0 45px 0;
}

.page-heading {
    color: var(--text);
    font-size: 34px;
    font-weight: 700;
    margin-top: 20px;
    margin-bottom: 12px;
}

.gold-label {
    color: var(--gold);
    letter-spacing: 3px;
    font-size: 12px;
    font-weight: 600;
}

.weekly-card {
    background: var(--card);
    border: 1px solid #8D7957;
    border-radius: 22px;
    padding: 28px 18px;
    text-align: center;
    margin-top: 40px;
}

.progress-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 20px;
    margin: 12px 0;
}

div.stButton > button {
    background: var(--card);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 20px;
    min-height: 100px;
    width: 100%;
    font-size: 22px;
    font-weight: 600;
    transition: all 0.25s ease;
}

div.stButton > button:hover {
    background: #25262B;
    color: var(--gold);
    border: 1px solid var(--gold);
}

div[data-testid="column"] div.stButton > button {
    min-height: 125px;
    font-size: 18px;
    border-radius: 18px;
}

div[data-testid="stMetric"] {
    background: var(--card);
    border: 1px solid var(--border);
    padding: 16px;
    border-radius: 15px;
}

div[data-testid="stMetricValue"] {
    color: var(--gold);
}

.stTextInput input,
.stTextArea textarea {
    background: var(--card);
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


# =========================================================
# PROFILES AND SUBJECTS
# =========================================================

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

PROFILES = ["Syma", "Sabeela", "Rehan"]

TOOLS = [
    "Upload PDF",
    "Ask AI",
    "Flashcards",
    "AI Summarizer",
    "Quiz Generator",
    "My Progress"
]


# =========================================================
# SESSION STATE
# =========================================================

defaults = {
    "profile": None,
    "page": "Profiles",
    "subject": None,
    "tool": None,
    "documents": {},
    "flashcards": {},
    "study_seconds": {},
    "chat_history": [],
    "quiz_questions": [],
    "quiz_answers": {},
    "quiz_score": None,
    "last_heartbeat": None,
    "session_id": str(uuid.uuid4()),
    "last_activity_day": str(date.today())
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# DATABASE CONNECTION
# =========================================================

def get_supabase():

    if create_client is None:
        return None

    try:
        url = st.secrets["SUPABASE_URL"]
        key = st.secrets["SUPABASE_ANON_KEY"]

        return create_client(url, key)

    except Exception:
        return None


db = get_supabase()


# =========================================================
# WEEK CALCULATION
# =========================================================

def current_week_start():
    today = date.today()
    monday = today - timedelta(days=today.weekday())
    return monday.isoformat()


# =========================================================
# ACTIVE APP TIME TRACKING
# =========================================================

def record_active_time():

    if st.session_state.profile is None:
        return

    now = time.time()
    previous = st.session_state.last_heartbeat

    st.session_state.last_heartbeat = now

    if previous is None:
        return

    elapsed = int(now - previous)

    # Cap a single heartbeat to avoid counting long idle gaps.
    elapsed = max(0, min(elapsed, 45))

    if elapsed == 0:
        return

    profile = st.session_state.profile

    # Local session total
    st.session_state.study_seconds[profile] = (
        st.session_state.study_seconds.get(profile, 0)
        + elapsed
    )

    # Shared weekly database total
    if db is not None:

        try:
            db.table("activity_logs").insert({
                "profile": profile,
                "week_start": current_week_start(),
                "seconds": elapsed,
                "session_id": st.session_state.session_id
            }).execute()

        except Exception:
            pass


def get_weekly_totals():

    totals = {person: 0 for person in PROFILES}

    if db is None:
        totals.update(st.session_state.study_seconds)
        return totals

    try:
        result = (
            db.table("activity_logs")
            .select("profile,seconds")
            .eq("week_start", current_week_start())
            .execute()
        )

        for item in result.data:

            person = item["profile"]

            if person in totals:
                totals[person] += int(item["seconds"])

        return totals

    except Exception:
        return totals


# =========================================================
# PERIODIC REFRESH FOR TIME TRACKING
# =========================================================

if st.session_state.profile is not None:

    if st_autorefresh is not None:
        st_autorefresh(
            interval=30000,
            limit=None,
            key="hijdz_active_timer"
        )

    record_active_time()


# =========================================================
# AI CONNECTION
# =========================================================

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


def ask_ai(question, context=""):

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
                "You are a university study assistant. "
                "Use the uploaded notes as your primary source. "
                "Do not invent information. If the answer is "
                "not in the notes, say so clearly. "
                "Explain in simple student-friendly language."
            ),
            input=(
                "STUDY MATERIAL:\n"
                + context[:50000]
                + "\n\nQUESTION:\n"
                + question
            )
        )

        return response.output_text

    except Exception as error:
        return f"AI error: {error}"


# =========================================================
# PDF FUNCTIONS
# =========================================================

def document_key(profile, subject):
    return f"{profile}::{subject}"


def extract_pdf(file):

    pdf = fitz.open(
        stream=file.getvalue(),
        filetype="pdf"
    )

    pages = []

    for number, page in enumerate(pdf, start=1):

        content = page.get_text()

        if content.strip():
            pages.append(
                f"[Page {number}]\n{content}"
            )

    return "\n\n".join(pages)


def get_documents(profile, subject):

    key = document_key(profile, subject)

    return st.session_state.documents.get(key, [])


def get_context(profile, subject):

    docs = get_documents(profile, subject)

    return "\n\n".join(
        f"DOCUMENT: {doc['name']}\n{doc['text']}"
        for doc in docs
    )


# =========================================================
# NAVIGATION HELPERS
# =========================================================

def navigate(page):
    st.session_state.page = page
    st.rerun()


def back_button(destination):

    if st.button("← Back", key=f"back_{destination}"):
        navigate(destination)


def format_time(seconds):

    hours = seconds // 3600
    minutes = (seconds % 3600) // 60

    if hours:
        return f"{hours}h {minutes}m"

    return f"{minutes}m"


# =========================================================
# SCREEN 1: PROFILE SELECTION
# =========================================================

if st.session_state.page == "Profiles":

    st.markdown(
        '<div class="app-title">Hijdz Study</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="brand">PERSONAL LEARNING SPACE</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="main-heading">Who\'s studying today?</div>',
        unsafe_allow_html=True
    )

    for person in PROFILES:

        if st.button(
            person,
            key=f"select_{person}",
            use_container_width=True
        ):

            st.session_state.profile = person
            st.session_state.page = "Progress"
            st.session_state.last_heartbeat = time.time()
            st.rerun()

    st.stop()


# =========================================================
# CURRENT PROFILE
# =========================================================

profile = st.session_state.profile
branch = BRANCHES[profile]
subjects = SUBJECTS[profile]


# =========================================================
# SCREEN 2: YOUR PROGRESS
# =========================================================

if st.session_state.page == "Progress":

    st.markdown(
        '<div class="brand">HIJDZ STUDY</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-heading">Your Progress</div>',
        unsafe_allow_html=True
    )

    st.caption(f"{profile} · Semester 4")

    st.divider()

    totals = get_weekly_totals()

    own_week = totals.get(profile, 0)

    col1, col2 = st.columns(2)

    col1.metric(
        "Your time this week",
        format_time(own_week)
    )

    col2.metric(
        "Tracked this session",
        format_time(
            st.session_state.study_seconds.get(profile, 0)
        )
    )

    st.divider()

    st.markdown("### Weekly leaderboard")

    ranking = sorted(
        totals.items(),
        key=lambda item: item[1],
        reverse=True
    )

    if max(totals.values(), default=0) == 0:

        st.info(
            "Your weekly results will appear here "
            "as active time is recorded."
        )

    else:

        for position, (person, seconds) in enumerate(
            ranking,
            start=1
        ):

            st.markdown(
                f"""
                <div class="progress-card">
                    <div style="color:#C9AD7C;font-size:13px;">
                        RANK {position}
                    </div>
                    <div style="
                        color:#F5F3EF;
                        font-size:23px;
                        font-weight:600;
                        margin:8px 0;
                    ">
                        {person}
                    </div>
                    <div style="color:#A5A3A0;">
                        {format_time(seconds)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        winner = ranking[0][0]

        st.markdown(
            f"""
            <div class="weekly-card">
                <div class="gold-label">WEEKLY LEADER</div>
                <div style="
                    color:#F5F3EF;
                    font-size:30px;
                    font-weight:700;
                    margin:18px 0;
                ">
                    {winner}
                </div>
                <div style="color:#A5A3A0;">
                    {format_time(ranking[0][1])} tracked this week
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    if db is None:
        st.warning(
            "Shared leaderboard is not connected yet. "
            "Showing this session's available time only."
        )

    st.divider()

    if st.button(
        "Continue to Your Subjects",
        use_container_width=True
    ):
        navigate("Subjects")

    if st.button(
        "Switch Profile",
        use_container_width=True
    ):

        st.session_state.profile = None
        st.session_state.subject = None
        st.session_state.page = "Profiles"
        st.session_state.last_heartbeat = None
        st.rerun()

    st.stop()


# =========================================================
# SCREEN 3: YOUR SUBJECTS THIS SEMESTER
# =========================================================

if st.session_state.page == "Subjects":

    st.markdown(
        '<div class="brand">HIJDZ STUDY</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="page-heading">Hey {profile}!</div>',
        unsafe_allow_html=True
    )

    st.caption(f"{branch} · Semester 4")

    st.markdown(
        '<div class="page-heading">Your subjects this semester</div>',
        unsafe_allow_html=True
    )

    st.caption("Choose a subject to begin studying.")

    st.divider()

    for index, subject in enumerate(subjects):

        if st.button(
            subject,
            key=f"subject_{index}",
            use_container_width=True
        ):

            st.session_state.subject = subject
            st.session_state.page = "Tools"
            st.rerun()

    st.divider()

    st.markdown("### Your Progress")

    totals = get_weekly_totals()

    st.metric(
        "Your tracked time this week",
        format_time(totals.get(profile, 0))
    )

    if st.button("View Weekly Leaderboard"):
        navigate("Progress")

    st.stop()


# =========================================================
# SCREEN 4: SIX SUBJECT TOOLS
# =========================================================

if st.session_state.page == "Tools":

    subject = st.session_state.subject

    back_button("Subjects")

    st.markdown(
        '<div class="brand">HIJDZ STUDY</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="page-heading">{subject}</div>',
        unsafe_allow_html=True
    )

    st.caption(f"{profile} · Semester 4")

    st.divider()

    # Three rows and two columns.
    # Each box contains only the activity name.

    for row in range(3):

        columns = st.columns(2)

        for column in range(2):

            index = row * 2 + column
            tool_name = TOOLS[index]

            with columns[column]:

                if st.button(
                    tool_name,
                    key=f"tool_{index}",
                    use_container_width=True
                ):

                    st.session_state.tool = tool_name
                    st.session_state.page = "Tool"
                    st.rerun()

    st.stop()


# =========================================================
# SCREEN 5: TOOL CONTENT
# =========================================================

if st.session_state.page == "Tool":

    subject = st.session_state.subject
    tool = st.session_state.tool

    back_button("Tools")

    st.markdown(
        '<div class="brand">HIJDZ STUDY</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="page-heading">{tool}</div>',
        unsafe_allow_html=True
    )

    st.caption(subject)

    st.divider()

    context = get_context(profile, subject)


    # -----------------------------------------------------
    # UPLOAD PDF
    # -----------------------------------------------------

    
    if tool == "Upload PDF":

        st.subheader("Your PDF Library")
        st.caption(f"{profile} · {subject}")

        uploaded_files = st.file_uploader(
            "Upload your study PDFs",
            type=["pdf"],
            accept_multiple_files=True,
            key=f"library_upload_{profile}_{subject}"
        )

        key = document_key(profile, subject)

        if key not in st.session_state.documents:
            st.session_state.documents[key] = []

        if uploaded_files:

            for file in uploaded_files:

                existing = [
                    doc["name"]
                    for doc in st.session_state.documents[key]
                ]

                if file.name in existing:
                    st.warning(
                        f"{file.name} is already in your library."
                    )
                    continue

                with st.spinner(f"Processing {file.name}..."):

                    pdf_bytes = file.getvalue()
                    extracted_text = extract_pdf(file)

                    st.session_state.documents[key].append({
                        "id": str(uuid.uuid4()),
                        "name": file.name,
                        "text": extracted_text,
                        "data": pdf_bytes,
                        "uploaded_at": datetime.now().strftime(
                            "%d %b %Y, %I:%M %p"
                        )
                    })

                st.success(f"{file.name} added to your library.")

        st.divider()

        st.subheader("Saved Documents")

        search = st.text_input(
            "Search PDFs",
            placeholder="Search by document name..."
        )

        documents = st.session_state.documents[key]

        filtered_documents = [
            doc for doc in documents
            if search.lower() in doc["name"].lower()
        ]

        st.caption(
            f"{len(filtered_documents)} document(s) found"
        )

        if not filtered_documents:

            st.info("No matching PDFs in your library.")

        else:

            for doc in filtered_documents:

                with st.container(border=True):

                    st.markdown(f"### {doc['name']}")

                    st.caption(
                        f"Added: {doc.get('uploaded_at', 'Previously uploaded')}"
                    )

                    col1, col2 = st.columns(2)

                    with col1:

                        if "data" in doc:

                            st.download_button(
                                "Download PDF",
                                data=doc["data"],
                                file_name=doc["name"],
                                mime="application/pdf",
                                key=f"download_{doc['id']}"
                            )

                    with col2:

                        if st.button(
                            "Delete",
                            key=f"delete_{doc['id']}"
                        ):

                            documents.remove(doc)
                            st.rerun()

                    with st.expander("Read extracted notes"):

                        st.text_area(
                            "PDF content",
                            doc["text"],
                            height=250,
                            key=f"preview_{doc['id']}"
                        )


    
    # ------------------------------

    elif tool == "Ask AI":

        st.subheader("Ask anything about your subject")

        if not context:
            st.info("Upload a PDF first so AI can use your notes.")

        question = st.text_area(
            "Your question",
            placeholder="Ask your question here..."
        )

        if st.button("Ask AI"):

            if question.strip():

                with st.spinner("Thinking..."):

                    answer = ask_ai(question, context)

                st.markdown("### Answer")
                st.write(answer)

                st.session_state.chat_history.append({
                    "subject": subject,
                    "question": question,
                    "answer": answer
                })

            else:
                st.warning("Please enter a question.")

        st.divider()

        st.subheader("Previous questions")

        for item in reversed(st.session_state.chat_history):

            if item["subject"] == subject:

                with st.expander(item["question"]):
                    st.write(item["answer"])


    # -----------------------------------------------------
    # FLASHCARDS
    # -----------------------------------------------------

    elif tool == "Flashcards":

        key = document_key(profile, subject)

        if key not in st.session_state.flashcards:
            st.session_state.flashcards[key] = []

        st.subheader("Create a flashcard")

        with st.form("flashcard_form"):

            question = st.text_input("Question")
            answer = st.text_area("Answer")

            submitted = st.form_submit_button("Save Flashcard")

            if submitted:

                if question.strip() and answer.strip():

                    st.session_state.flashcards[key].append({
                        "question": question,
                        "answer": answer
                    })

                    st.success("Flashcard saved.")

                else:
                    st.warning("Fill in both fields.")

        st.divider()

        st.subheader("Your flashcards")

        for index, card in enumerate(
            st.session_state.flashcards[key]
        ):

            with st.expander(card["question"]):

                st.write(card["answer"])

                if st.button(
                    "Delete",
                    key=f"delete_card_{index}"
                ):

                    st.session_state.flashcards[key].pop(index)
                    st.rerun()


    # -----------------------------------------------------
    # AI SUMMARIZER
    # -----------------------------------------------------

    elif tool == "AI Summarizer":

        st.subheader("Summarize your notes")

        if not context:
            st.info("Upload a PDF first.")

        else:

            style = st.selectbox(
                "Choose summary style",
                [
                    "Short summary",
                    "Detailed notes",
                    "Exam preparation notes",
                    "Important definitions and formulas"
                ]
            )

            if st.button("Generate Summary"):

                with st.spinner("Creating summary..."):

                    result = ask_ai(
                        f"Create {style} from these notes. "
                        "Use headings and bullet points.",
                        context
                    )

                st.markdown("### Your Summary")
                st.write(result)


    # -----------------------------------------------------
    # QUIZ GENERATOR
    # -----------------------------------------------------

    elif tool == "Quiz Generator":

        st.subheader("Test your knowledge")

        if not context:
            st.info("Upload a PDF first.")

        else:

            number = st.selectbox(
                "Number of questions",
                [5, 10, 15]
            )

            if st.button("Generate Quiz"):

                prompt = f"""
                Create {number} multiple-choice questions using
                only the supplied notes.

                Return valid JSON in this format:
                {{
                    "questions": [
                        {{
                            "question": "Question",
                            "options": [
                                "Option A",
                                "Option B",
                                "Option C",
                                "Option D"
                            ],
                            "answer": 0,
                            "explanation": "Explanation"
                        }}
                    ]
                }}

                The answer is the zero-based correct option index.
                """

                with st.spinner("Generating quiz..."):

                    result = ask_ai(prompt, context)

                try:

                    start = result.find("{")
                    end = result.rfind("}") + 1

                    data = json.loads(result[start:end])

                    st.session_state.quiz_questions = (
                        data["questions"]
                    )

                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_score = None

                except Exception:
                    st.error("Could not generate quiz. Try again.")

            if st.session_state.quiz_questions:

                st.divider()

                for index, item in enumerate(
                    st.session_state.quiz_questions
                ):

                    st.markdown(
                        f"**Q{index + 1}. {item['question']}**"
                    )

                    selected = st.radio(
                        "Select answer",
                        item["options"],
                        index=None,
                        key=f"answer_{index}"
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

                        st.write(
                            f"Q{index + 1}: {item['question']}"
                        )

                        st.write(
                            "Correct answer: "
                            + item["options"][item["answer"]]
                        )

                        st.caption(item["explanation"])


    # -----------------------------------------------------
    # MY PROGRESS
    # -----------------------------------------------------

    elif tool == "My Progress":

        st.subheader("Your weekly progress")

        totals = get_weekly_totals()

        st.metric(
            "Your time this week",
            format_time(totals.get(profile, 0))
        )

        st.markdown("### Weekly leaderboard")

        ranking = sorted(
            totals.items(),
            key=lambda item: item[1],
            reverse=True
        )

        for position, (person, seconds) in enumerate(
            ranking,
            start=1
        ):

            st.write(
                f"{position}. **{person}** — "
                f"{format_time(seconds)}"
            )

        if st.button("Open Full Progress Page"):
            navigate("Progress")


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption("HIJDZ STUDY · PERSONAL LEARNING SPACE")
