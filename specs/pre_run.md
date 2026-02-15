
# 🗄️ Pre-Run: Populate the Knowledge Base

Before starting the chatbot, populate the database with demo data.

Run:

```bash
python populate_db.py
```

This script:

- Creates a `spending_events` table  
- Creates an `electricity_plans` table  
- Populates both with synthetic demo data  

---

## 📊 Why Synthetic Data?

For this Proof of Concept:

- No real customer data is assumed.
- Realistic but synthetic records are generated.
- The dataset is intentionally simple to:
  - Make demo validation easy
  - Avoid premature over-engineering
  - Focus on chatbot reasoning and workflow orchestration

---

## 🧾 Demo Dataset Design

### Spending Events

- Single hypothetical customer  
- 12 months of billing data  
- Mostly on `"Standard Plan"`  
- Switched to `"Eco Plan"` in selected months  
- Clear variation in monthly charges  

### Electricity Plans

- Multiple dummy subscription plans  
- Different pricing models  
- Designed to test recommendation logic  

---

# ▶️ Start the Application

After populating the database:

```bash
python main.py
```

The chatbot is now ready to accept user queries.


