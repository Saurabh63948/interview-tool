import os
from dotenv import load_dotenv
import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint

# Load environment variables
load_dotenv()

st.set_page_config(page_title="Chatbot", layout="centered")
st.title("🤖 Hugging Face Chatbot")

# Session State Initialization
if "setup_complete" not in st.session_state:
    st.session_state.setup_complete = False


def complete_setup():
    st.session_state.setup_complete = True


#STEP 1: SETUP FORM 
if not st.session_state.setup_complete:
    st.subheader("Personal Information", divider="rainbow")
    if "name" not in st.session_state:
        st.session_state["name"] = ""
    if "experience" not in st.session_state:
        st.session_state["experience"] = ""
    if "skills" not in st.session_state:
        st.session_state["skills"] = ""

    st.session_state["name"] = st.text_input(
        label="Name",
        value=st.session_state["name"],
        placeholder="Enter your name",
    )

    st.session_state["experience"] = st.text_area(
        label="Experience",
        value=st.session_state["experience"],
        placeholder="Describe your experience",
    )

    st.session_state["skills"] = st.text_area(
        label="Skills",
        value=st.session_state["skills"],
        placeholder="List your skills",
    )

    st.subheader("Company and Position", divider="rainbow")

    col1, col2 = st.columns(2)
    with col1:
        st.session_state["level"] = st.radio(
            "Choose level", options=["Junior", "Mid-level", "Senior"]
        )

    with col2:
        st.session_state["position"] = st.selectbox(
            "Choose a position",
            (
                "Data Scientist",
                "Data engineer",
                "ML Engineer",
                "BI Analyst",
                "Financial Analyst",
                "Full Stack Developer",
            ),
        )

    st.session_state["company"] = st.selectbox(
        "Choose a Company", ("Amazon", "Meta", "Udemy", "Nestle", "Other")
    )

    if st.button("Start Interview", on_click=complete_setup):
        st.rerun()

#STEP 2: CHAT INTERFACE
else:
    # Hugging Face API Key Check
    api_key = os.getenv("HF_API_KEY")
    if not api_key:
        st.error("Please set your HF_API_KEY in the .env file.")
        st.stop()

    # Initialize LLM and Chat Model
    llm = HuggingFaceEndpoint(
        repo_id="meta-llama/Llama-3.1-8B-Instruct",
        huggingfacehub_api_token=api_key,
        temperature=0.7,
        max_new_tokens=250,
    )
    chat_model = ChatHuggingFace(llm=llm)

    st.info("Start by introducing yourself.", icon="ℹ️")

    # Initialize Chat History with System Prompt formatted properly
    if "messages" not in st.session_state:
        system_prompt = (
            "You are an HR executive that interviews an interviewee called {name} "
            "with experience: {experience} and skills: {skills}. "
            "You should interview him for the position {level} {position} at the company {company}."
        ).format(
            name=st.session_state["name"],
            experience=st.session_state["experience"],
            skills=st.session_state["skills"],
            level=st.session_state["level"],
            position=st.session_state["position"],
            company=st.session_state["company"],
        )

        st.session_state.messages = [
            {"role": "system", "content": system_prompt}
        ]

    # Display previous messages (Skipping system prompt for UI)
    for message in st.session_state.messages:
        if message["role"] != "system":
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    # Chat Input
    if prompt := st.chat_input("Your answer..."):
        # Display user message instantly
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Convert state history to LangChain message formats
        history = []
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                history.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "system":
                history.append(SystemMessage(content=msg["content"]))
            else:
                history.append(AIMessage(content=msg["content"]))

        # Generate and display assistant response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = chat_model.invoke(history)
                st.markdown(response.content)

        # Save assistant response to history
        st.session_state.messages.append(
            {"role": "assistant", "content": response.content}
        )