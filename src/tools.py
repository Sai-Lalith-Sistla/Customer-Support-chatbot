"""
Tool Definitions for Customer Support Chatbot

This module defines:
1. Spending Assistant tools
2. Recommendation Assistant tools
3. Shared tools (CompleteOrEscalate)
4. Primary routing tools
"""

import sqlite3
from typing import List
from langchain_core.tools import tool
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Spending Assistant Tools
# ---------------------------------------------------------------------------

@tool
def fetch_spending_events(sql_query: str) -> str:
    """
    Fetch spending events from the "spending_events" SQL table.

    Table schema:
    {
        event_id: INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id: INTEGER,
        plan_name: TEXT NOT NULL,
        billing_start: DATE NOT NULL,
        billing_end: DATE NOT NULL,
        amount_due: REAL
    }

    Note:
    - customer_id is always 1 in this demo.
    - The LLM dynamically generates the SQL query.
    """

    conn = sqlite3.connect("demo.db")
    cursor = conn.cursor()

    cursor.execute(sql_query)
    result = cursor.fetchall()

    message = ""
    for entry in result:
        message += f"\n{entry}"

    conn.close()

    return message


# ---------------------------------------------------------------------------
# Recommendation Assistant Tools
# ---------------------------------------------------------------------------

@tool
def list_supported_plans() -> str:
    """
    Returns a list of electricity plans supported by the system.
    """

    plans: List[str] = [
        "Standard Plan",
        "Eco Plan",
        "Night Plan",
    ]

    return f"Supported plans are: {plans}"


@tool
def fetch_plan_description(sql_query: str) -> str:
    """
    Fetch detailed description of an electricity plan
    from the "electricity_plans" SQL table.

    Table schema:
    {
        plan_id: INTEGER PRIMARY KEY AUTOINCREMENT,
        plan_name: TEXT NOT NULL,
        plan_description: TEXT NOT NULL,
        selling_points: TEXT NOT NULL
    }

    The LLM dynamically generates the SQL query.
    """

    conn = sqlite3.connect("demo.db")
    cursor = conn.cursor()

    cursor.execute(sql_query)
    result = cursor.fetchall()

    message = ""
    for entry in result:
        message += f"\n{entry}"

    conn.close()

    return message


# ---------------------------------------------------------------------------
# Shared Tool: Complete or Escalate
# ---------------------------------------------------------------------------

class CompleteOrEscalate(BaseModel):
    """
    Marks the current workflow as complete or escalates control
    back to the Primary assistant.
    """

    cancel: bool = True
    reason: str


    """
    If you are sing OpenAI, you can use the following dict in the class too
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "cancel": True,
                    "reason": "User changed their mind."
                },
                {
                    "cancel": True,
                    "reason": "Task completed successfully."
                },
                {
                    "cancel": False,
                    "reason": "I will try another approach."
                },
            ]
        }
    }
    """
    


# ---------------------------------------------------------------------------
# Primary Assistant Routing Tools
# ---------------------------------------------------------------------------

class ToSpendingAssistant(BaseModel):
    """
    Transfers control to the Spending assistant.
    """

    request: str = Field(
        description="Clarifications the spending assistant should consider."
    )


class ToRecommendationAssistant(BaseModel):
    """
    Transfers control to the Recommendation assistant.
    """

    request: str = Field(
        description="Clarifications the recommendation assistant should consider."
    )
