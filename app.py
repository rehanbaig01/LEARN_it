import streamlit as st

st.set_page_config(
    page_title="LEARN_it",
    page_icon="📚",
    layout="wide"
)

st.title("📚 LEARN_it")
st.subheader("Your Personal AI Study Assistant")

st.write("Study smarter. Learn faster.")

st.sidebar.title("Menu")

option = st.sidebar.selectbox(
    "Select a feature",
    [
        "Home",
        "Chat with PDF",
        "AI Summarizer",
        "Quiz Generator",
        "Flashcards"
    ]
)

if option == "Home":
    st.header("Welcome to LEARN_it!")
    st.write("Your learning journey starts here.")

elif option == "Chat with PDF":
    st.header("Chat with your PDF")
    st.info("PDF chat feature coming soon!")

elif option == "AI Summarizer":
    st.header("AI Notes Summarizer")
    st.info("Summarizer coming soon!")

elif option == "Quiz Generator":
    st.header("AI Quiz Generator")
    st.info("Quiz generator coming soon!")

elif option == "Flashcards":
    st.header("Smart Flashcards")
    st.info("Flashcards coming soon!")