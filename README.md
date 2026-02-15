# ⚡ Customer-Support-Chatbot  
Agentic AI PoC using LangGraph, LangChain, RAG & Vector Database

An end-to-end **agentic customer support chatbot** designed for an electricity company.

This project demonstrates how LLM-powered agents can:

- Replace repetitive call-center workflows  
- Retrieve structured company data  
- Recommend personalized electricity plans  
- Maintain natural, polite conversations  
- Handle exits gracefully  
- Authenticate and identify users  

---

## 📌 Problem Statement

Traditional customer support flow:

Customer → Call Center → Company Data → Electricity Company  

Problems:
- Manual
- Repetitive
- Slow
- Expensive

This PoC replaces repetitive workflows with an AI Assistant that directly interacts with company data and business logic.

Customer → AI Assistant → Company Data → Electricity Company  

Faster. Scalable. Context-aware.

![Problem Statement](./assets/Problem_statement.jpg)



---

## 🎯 Key Chatbot Capabilities

### 1️⃣ Billing Inquiries

The chatbot can:

- Tell me my bills over the past three months  
- How much did I pay for electricity in January?  
- Why is my bill higher this month?  

---

### 2️⃣ Plan Recommendations

The chatbot can:

- Recommend electricity plans based on usage  
- Suggest plans under a specific monthly budget  
- Compare alternatives  

Example:

> "Which plan do you recommend for a household of three?"

---


## 🧭 High-Level Agentic Flow

1. User input  
2. Intent detection  
3. Route via LangGraph node  
4. Invoke appropriate tool:
   - Billing retrieval tool  
   - Plan recommendation tool  
   - Filtering tool  
5. Generate response using LLM + retrieved data  
6. Maintain conversation state  
7. Handle exit or next action  

---

## 🏗️ Architecture Overview

This solution combines:

- **LLMs** → Natural language understanding  
- **LangGraph** → Complex multi-step interaction flows  
- **LangChain** → Tool orchestration & integration  
- **RAG (Retrieval Augmented Generation)** → Context-aware responses  
- **Vector Database** → Semantic retrieval  
- **Structured Database** → Billing & plan data  

---

### Find 

**[Technical Specifications Here](./specs/technical_spec.md)**

**[Functional Specifications,  Interaction Design Approach, Behavioral Design Principles Here](./specs/functional_spec.md)**


## 🔐 Security Considerations (Initial)

- User-specific data scoping  
- Controlled database access  
- Tool-restricted data exposure  
- No direct model-level raw DB dumping  

---

## 🚀 Why This Project Matters

This PoC demonstrates:

- Structured agentic design (not just prompt chaining)  
- Practical LLM + database integration  
- Real-world enterprise support use-case  
- Scalable architecture for production adaptation  


## Scope of our project

The primary focus of this PoC is:

- Agentic workflow design
- Tool-mediated structured data access
- LLM + orchestration integration
- Conversation behavior engineering

Out of scope:

- Front-end polish
- Production security hardening
- Scalable infra deployment

![Data Flow](./assets/data%20flow.png)
---



# 🚀 Running the Project

## 🔧 Prerequisites

Before running the project, ensure the following:

1. A Python virtual environment is activated  
   - Python 3.12.8 recommended  

2. Dependencies are installed:

```bash
pip install -r requirements.txt
```

3. An active LLM provider is configured:
   - OpenAI API key
   - GEMINI API key ( I used this one for the PoC!! )
   - OR local LLM server (e.g., Ollama)

If using OpenAI:

```bash
export GOOGLE_API_KEY="your_key_here"
```

or 

```powershell
$env:GOOGLE_API_KEY="your_key_here"
```

remember! to run the app in the same bash or powershell terminal

![Sample Run](./assets/sample_run_1.png)

---

## 🗄️ Pre-Run: Populate the Knowledge Base

**[Populate Knowledge base .. Read Here](./specs/pre_run.md)**
