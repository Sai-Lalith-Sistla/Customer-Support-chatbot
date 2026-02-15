
## 📋 Functional Specifications (Non-Exhaustive)

| ID   | Feature |
|------|---------|
| FS1  | Clarifying questions |
| FS2  | Plan recommendation based on customer needs |
| FS3  | Past bills retrieval |
| FS4  | Past bills filtering |
| FS5  | Natural, polite, user-friendly responses |
| FS6  | Graceful exits |
| FS7  | User authentication & identification |

---

## 🧠 Interaction Design Approach

We started from representative dialogs and extracted:

- Agentic graph structure  
- Required tools  
- Prompt design strategy  
- Integration requirements  

The system is designed behavior-first, not just model-first.

---

## 🧩 Behavioral Design Principles

### ✅ Clarifying Questions
The chatbot must:
- Ask about usage patterns  
- Ask about budget constraints  
- Reduce ambiguity before recommending  

### ✅ Natural & Polite Responses
- Human-like tone  
- No robotic phrasing  
- Contextually appropriate responses  

### ✅ Graceful Exits
If user says:
> "No, that’s all. Bye."

Bot responds:
> "Have a great day!"

### ✅ User Authentication & Identification
The system must:
- Identify which customer is interacting  
- Retrieve relevant billing data  
- Avoid cross-user data leakage  

---

# 💬 Representative Scenarios


## 🔹 Scenario 1: Plan Recommendation

**Context:** User wants cheaper plan options.

User:
> My electricity bill is too high. Do you offer any cheaper plans?

Bot:
> I can definitely help with that!  
> To suggest the best plan, could you tell me about your typical electricity usage and your monthly budget?

User:
> I’d like to spend less than $100 per month.

Bot:
> Based on your needs, I’d recommend {plan_name}.  
> This plan is designed for {plan_scope}  
> and would cost approximately {cost} per month.

### Extracted Requirements

- Clarifying questions  
- Budget awareness  
- Usage awareness  
- Plan selection logic  
- Natural tone  
- Graceful follow-up  

---

## 🔹 Scenario 2: Spending Review

**Context:** User wants past bills.

User:
> I want a detailed report of all my electricity bills over the past two months.

Bot:
> January 2025: $74  
> February 2025: $67  
>  
> Would you like to see a breakdown of your usage during those months?

Further filtering:

User:
> Give me a list of all months in 2024 where my bill was over $70.

Bot:
> April 2024: $71  
> July 2024: $80  
> August 2024: $78  

### Extracted Requirements

- Data retrieval  
- Date filtering  
- Conditional filtering  
- Context carry-over  

---