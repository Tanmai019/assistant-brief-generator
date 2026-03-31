import streamlit as st
import os
from dotenv import load_dotenv
from openai import OpenAI
from prompts import SYSTEM_PROMPT
from rag_utils import build_chunk_index, retrieve_relevant_chunks, format_context

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

st.set_page_config(page_title="AI Assistant Builder Brief Generator", layout="wide")

SECTIONS = [
    "Problem Statement",
    "Primary Users",
    "Assistant Goal",
    "Data / Inputs Needed",
    "Risks / Guardrails",
    "Evaluation Metrics",
    "Rollout Considerations / Open Questions",
    "Assumptions Made"
]

@st.cache_resource
def get_chunk_index():
    return build_chunk_index(client)

def parse_sections(output: str) -> dict:
    parsed_output = {section: "" for section in SECTIONS}
    current_section = None

    for raw_line in output.split("\n"):
        line = raw_line.strip()
        if not line:
            continue

        matched = False
        for section in SECTIONS:
            if section.lower() in line.lower():
                current_section = section
                matched = True
                break

        if not matched and current_section:
            parsed_output[current_section] += line + "\n"

    return parsed_output

def generate_brief(user_request: str, use_case_type: str, retrieved_context: str) -> str:
    enriched_user_prompt = f"""
Use case category: {use_case_type}

Workflow request:
{user_request}

Relevant source context:
{retrieved_context}

Instructions:
- Use the retrieved source context when it is relevant.
- Prefer retrieved context over generic assumptions when there is a difference.
- Do not invent policy-specific claims that are not supported by the retrieved context.
- Generate the structured assistant brief using the required section headings.
- Include a final section called Assumptions Made.
"""

    response = client.chat.completions.create(
        model="gpt-5.4-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": enriched_user_prompt}
        ],
        temperature=0.5
    )

    return response.choices[0].message.content

if "user_input" not in st.session_state:
    st.session_state.user_input = ""

st.title("AI Assistant Builder Brief Generator")

st.markdown("""
**Purpose:** Convert an ambiguous healthcare workflow request into a structured assistant brief for product discovery.

This version adds lightweight retrieval grounding so the generated brief can be informed by healthcare workflow and governance reference material.
""")

st.subheader("Choose a use case category")
use_case_type = st.selectbox(
    "Use case category",
    [
        "Clinical documentation",
        "Care coordination",
        "Patient communication",
        "Operational workflow",
        "Other / Unknown"
    ]
)

st.subheader("Quick demo presets")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("Discharge summaries"):
        st.session_state.user_input = "Nurses need help with discharge summaries"

with col2:
    if st.button("Follow-up coordination"):
        st.session_state.user_input = "Care coordinators struggle to track follow-up appointments after discharge"

with col3:
    if st.button("Morning rounds summary"):
        st.session_state.user_input = "Physicians need help summarizing patient history before morning rounds"

st.subheader("Enter a workflow request")
user_input = st.text_area(
    "Workflow request",
    height=150,
    placeholder="Type a vague healthcare workflow request...",
    key="user_input"
)

generate_button = st.button("Generate Assistant Brief")

if generate_button:
    if not user_input.strip():
        st.warning("Please enter a workflow request.")
    else:
        with st.spinner("Retrieving relevant context and generating brief..."):
            try:
                chunk_index = get_chunk_index()
                top_chunks = retrieve_relevant_chunks(client, chunk_index, user_input, top_k=3)
                retrieved_context = format_context(top_chunks)

                output = generate_brief(user_input, use_case_type, retrieved_context)
                parsed_output = parse_sections(output)

                st.success("Brief generated successfully. Review structured assistant design below.")

                with st.expander("Retrieved source context used for grounding"):
                    st.text(retrieved_context)

                st.subheader("Generated Assistant Brief")

                for section in SECTIONS:
                    st.markdown(f"### {section}")
                    content = parsed_output[section].strip()

                    if content:
                        st.markdown(content)
                    else:
                        st.markdown("_No content generated_")

                st.caption("Note: Output is a draft assistant brief. Final validation required before deployment.")

            except Exception as e:
                st.error(f"Error: {str(e)}")