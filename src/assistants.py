"""
Assistants Implementation

This module defines three assistants used in the LangGraph architecture:

1. Primary Assistant
2. Spending Assistant
3. Recommendation Assistant

Architecture Notes
------------------
- Each assistant wraps a Runnable (LLM + prompt + tool bindings).
- Non-primary assistants can:
    1) Respond to user (END node)
    2) Call their tool node
    3) Exit workflow via CompleteOrEscalate -> "leave_skill"
- Primary assistant can:
    1) Respond to user (END)
    2) Route to Spending assistant
    3) Route to Recommendation assistant
    4) Call its own tools
"""

from langchain_core.runnables import Runnable, RunnableConfig
from langgraph.prebuilt import tools_condition
from langgraph.graph import END
from src.state import ChatbotState
from src.tools import (
    list_supported_plans,
    fetch_plan_description,
    ToSpendingAssistant,
    ToRecommendationAssistant,
    fetch_spending_events,
    CompleteOrEscalate,
)
from src.prompts import primary_prompt, spending_prompt, recommendation_prompt

# ---------------------------------------------------------------------------
# Base Assistant
# ---------------------------------------------------------------------------

class Assistant:
    """
    Base assistant class.

    All assistants inherit from this class.
    Each assistant:
        - Has a Runnable (LLM + prompt + tools)
        - Has a name
        - Has a list of tools
    """

    def __init__(self, runnable: Runnable, name: str, tools: list):
        self.runnable = runnable
        self.name = name
        self.tools = tools

    def __call__(self, state: "ChatbotState", config: RunnableConfig):
        """
        Invokes the assistant LLM.

        Ensures that only meaningful outputs are returned.
        If the LLM returns empty content (e.g., during tool calling),
        it retries until real output is generated.
        """

        while True:
            result = self.runnable.invoke(state)

            # Check for empty content (common during tool calls)
            if not result.tool_calls and (
                not result.content
                or isinstance(result.content, list)
                and not result.content[0].get("text")
            ):
                # Force the LLM to respond with actual output
                messages = state["messages"] + [
                    ("user", "Respond with a real output.")
                ]
                state = {**state, "messages": messages}
            else:
                break

        return {"messages": result}

    def route_non_primary_assistants(self, state: "ChatbotState"):
        """
        Routing logic for Spending and Recommendation assistants.

        Possible routes:
            - END (respond to user)
            - Tool node
            - "leave_skill" (after CompleteOrEscalate tool)
        """

        route = tools_condition(state)

        # If assistant is responding directly to user
        if route == END:
            return END

        tool_calls = state["messages"][-1].tool_calls

        # Check if CompleteOrEscalate tool was called
        did_cancel = any(
            tc["name"] == CompleteOrEscalate.__name__
            for tc in tool_calls
        )

        if did_cancel:
            return "leave_skill"

        return f"{self.name}_tools"


# ---------------------------------------------------------------------------
# Spending Assistant
# ---------------------------------------------------------------------------

class SpendingAssistant(Assistant):
    """
    Handles spending and billing related queries.
    """

    def __init__(self, llm: Runnable, name="spending_assistant"):
        tools = [
            fetch_spending_events,
            CompleteOrEscalate
        ]

        # Bind tools to the LLM and chain with spending prompt
        runnable = spending_prompt | llm.bind_tools(tools)

        super().__init__(
            runnable=runnable,
            name=name,
            tools=tools
        )


# ---------------------------------------------------------------------------
# Recommendation Assistant
# ---------------------------------------------------------------------------

class RecommendationAssistant(Assistant):
    """
    Handles plan recommendation workflow.
    """

    def __init__(self, llm: Runnable, name="recommendation_assistant"):
        tools = [
            list_supported_plans,
            fetch_plan_description,
            CompleteOrEscalate
        ]

        # Bind tools to LLM and chain with recommendation prompt
        runnable = recommendation_prompt | llm.bind_tools(tools)

        super().__init__(
            runnable=runnable,
            name=name,
            tools=tools
        )


# ---------------------------------------------------------------------------
# Primary Assistant
# ---------------------------------------------------------------------------

class PrimaryAssistant(Assistant):
    """
    Entry-point assistant.

    Responsible for:
        - Responding directly to user
        - Routing to Spending assistant
        - Routing to Recommendation assistant
    """

    def __init__(self, llm: Runnable, name="primary_assistant"):
        tools = [
            ToSpendingAssistant,
            ToRecommendationAssistant
        ]

        runnable = primary_prompt | llm.bind_tools(tools)

        super().__init__(
            runnable=runnable,
            name=name,
            tools=tools
        )

    def route_primary_assistant(self, state: "ChatbotState"):
        """
        Routing logic for Primary assistant.

        Possible routes:
            - END
            - "enter_spending"
            - "enter_recommendation"
            - primary assistant tool node
        """

        route = tools_condition(state)

        if route == END:
            return END

        tool_calls = state["messages"][-1].tool_calls

        if tool_calls:
            tool_name = tool_calls[0]["name"]

            if tool_name == ToSpendingAssistant.__name__:
                return "enter_spending"

            elif tool_name == ToRecommendationAssistant.__name__:
                return "enter_recommendation"

            return "primary_assistant_tools"

        raise ValueError("Invalid route")
