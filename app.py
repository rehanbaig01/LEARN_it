
import streamlit as st

st.set_page_config(
    page_title="Hijdz_Study",
    page_icon="📚",
    layout="wide"
)

# Custom styling
st.markdown("""
<style>
.stApp {
    background-color: #111318;
    color: white;
}
[data-testid="stSidebar"] {
    background-color: #191c23;
}
.main-title {
    font-size: 34px;
    font-weight: 700;
    color: white;
}
.subtitle {
    color: #a0a5b1;
    font-size: 16px;
}
.feature {
    background: #20242d;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #303540;
    margin-bottom: 12px;
}
</style>
""", unsafe_allow_html=True)

# Sidebar
st.sidebar.title("📚 Hijdz_Study")
st.sidebar.caption("Your AI learning companion")
st.sidebar.divider()

page = st.sidebar.radio(
    "MENU",
    [
        "Home",
        "AI Chat",
        "Chat with PDF",
        "Summarizer",
        "Quiz Generator",
        "Flashcards"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Made for students ❤️")

# Home page
if page == "Home":

    st.markdown(
        '<div class="main-title">Hello, Learner 👋</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="subtitle">What would you like to study today?</p>',
        unsafe_allow_html=True
    )

    st.write("")
    st.markdown("### Your learning tools")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            '<div class="feature">💬 <b>AI Chat</b><br>'
            'Ask questions and learn concepts.</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="feature">📄 <b>Chat with PDF</b><br>'
            'Understand your study materials.</div>',
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            '<div class="feature">📝 <b>Summarizer</b><br>'
            'Turn lengthy notes into short notes.</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="feature">🎯 <b>Quiz Generator</b><br>'
            'Test your knowledge with MCQs.</div>',
            unsafe_allow_html=True
        )

    st.info("Select a tool from the sidebar to get started.")

# AI Chat
elif page == "AI Chat":

    st.title("💬 AI Study Assistant")
    st.caption("Ask anything. Learn everything.")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    prompt = st.chat_input("Ask your study question...")

    if prompt:
        st.session_state.messages.append(
            {"role": "user", "content": prompt}
        )

        with st.chat_message("user"):
            st.write(prompt)

        with st.chat_message("assistant"):
            st.write(
                "I'm your Hijdz_Study assistant! "
                "AI connection is coming soon."
            )

# PDF Upload
elif page == "Chat with PDF":

    st.title("📄 Chat with your PDF")
    st.write("Upload your notes or textbooks.")

    file = st.file_uploader(
        "Choose a PDF",
        type=["pdf"]
    )

    if file:
        st.success("PDF uploaded successfully!")

# Summarizer
elif page == "Summarizer":

    st.title("📝 AI Summarizer")
    st.write("Turn lengthy study material into concise notes.")

    notes = st.text_area("Paste your notes here")

    if st.button("Summarize"):
        st.info("AI summarization will be connected soon.")

# Quiz Generator
elif page == "Quiz Generator":

    st.title("🎯 Quiz Generator")
    st.write("Prepare for exams with practice questions.")

    topic = st.text_input("Enter your topic")

    if st.button("Generate Quiz"):
        st.info("AI quiz generation will be connected soon.")

# Flashcards
elif page == "Flashcards":

    st.title("🧠 Smart Flashcards")
    st.write("Create flashcards for quick revision.")

    st.info("AI flashcard generation will be connected soon.")
