# AI Assistant Builder Brief Generator

## Overview

This project converts **vague healthcare workflow requests** into **structured, deployable AI assistant designs**.

Instead of generating generic text, the system produces a **consistent assistant brief** that includes:

- Problem definition
- Target users
- Required data inputs
- Risks & guardrails
- Evaluation metrics
- Rollout considerations

This helps bridge the gap between **high-level ideas** and **real-world AI deployment** in healthcare.

---

## Problem

Healthcare AI ideas often start vague, for example:

> "Nurses need help with discharge summaries"

These requests lack:
- Clear users
- Data requirements
- Safety considerations
- Success metrics

Without structure, solutions are:
- Inconsistent
- Risky
- Not deployable

---

## 💡 Solution

This application introduces a **structured framework + lightweight RAG grounding** to transform vague inputs into:

Clear  
Consistent  
Safe  
Deployable assistant specifications  

---

## ⚙️ How It Works

1. **User Input**
   - Enter a vague workflow request
   - Optionally select a use case category

2. **Retrieval (RAG-style grounding)**
   - Injects domain context (healthcare workflows, guardrails)

3. **Structured LLM Reasoning**
   - Uses a prompt framework to enforce consistent sections

4. **Output**
   - Generates a structured assistant brief ready for product/clinical teams

---

## Demo Use Cases

- Discharge summary assistant  
- Follow-up coordination assistant  
- Morning rounds summary assistant  

---

## Tech Stack

- Python  
- Streamlit  
- OpenAI API  
- Lightweight Retrieval (RAG-style grounding)  

---

## Installation (Local)

```bash
git clone https://github.com/YOUR_USERNAME/assistant-brief-generator.git
cd assistant-brief-generator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Mac/Linux
# venv\Scripts\activate   # Windows

pip install -r requirements.txt
