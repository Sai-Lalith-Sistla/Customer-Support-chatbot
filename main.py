"""
Main entry point for the Customer Support Chatbot.
Implements LangGraph graph construction and execution.
"""

import os
import json
from copy import deepcopy
from typing import Dict, Literal, Callable, TypedDict

from dotenv import load_dotenv
from colorama import Fore, init

from langchain_core.messages import ToolMessage, HumanMessage
from langchain_core.runnables import RunnableLambda
from langgraph.prebuilt import ToolNode
from langgraph.graph import END, START, StateGraph
from langgraph.checkpoint.memory import MemorySaver, BaseCheckpointSaver

# 🔁 Gemini instead of OpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
# Local imports
from src.state import ChatbotState
from src.assistants import (
    PrimaryAssistant,
    SpendingAssistant,
    RecommendationAssistant,
)
from src.tools import *
from src.prompts import *


# ---------------------------------------------------------------------------
# Tool Error Handling
# ---------------------------------------------------------------------------

def handle_tool_error(state) -> dict:
    error = state.get("error")
    tool_calls = state["messages"][-1].tool_calls

    return {
        "messages": [
            ToolMessage(
                content=f"Error: {repr(error)}\nPlease fix your mistakes.",
                tool_call_id=tc["id"],
            )
            for tc in tool_calls
        ]
    }


def create_tool_node_with_fallback(tools: list):
    return ToolNode(tools).with_fallbacks(
        [RunnableLambda(handle_tool_error)],
        exception_key="error",
    )


# ---------------------------------------------------------------------------
# Dialog Stack Utilities
# ---------------------------------------------------------------------------

def pop_dialog_state(state) -> dict:
    """
    Leave specialized workflow and return to primary assistant.
    """

    messages = []

    if state["messages"][-1].tool_calls:
        messages.append(
            ToolMessage(
                content=(
                    "Resuming dialog with the primary assistant. "
                    "Reflect on the past conversation and assist the user."
                ),
                tool_call_id=state["messages"][-1].tool_calls[0]["id"],
            )
        )

    return {
        "dialog_state": "pop",
        "messages": messages,
    }


def create_entry_node(assistant_name: str, new_dialog_state: str) -> Callable:
    def entry_node(state: ChatbotState) -> dict:
        tool_call_id = state["messages"][-1].tool_calls[0]["id"]

        return {
            "messages": [
                ToolMessage(
                    content=(
                        f"The assistant is now the {assistant_name}. "
                        "Reflect on the above conversation and use your tools if needed. "
                        "If the task changes, call CompleteOrEscalate."
                    ),
                    tool_call_id=tool_call_id,
                )
            ],
            "dialog_state": new_dialog_state,
        }

    return entry_node


def route_to_workflow(
    state: ChatbotState,
) -> Literal[
    "primary_assistant",
    "spending_assistant",
    "recommendation_assistant",
]:
    dialog_state = state.get("dialog_state")

    if not dialog_state:
        return "primary_assistant"

    return dialog_state[-1]


# ---------------------------------------------------------------------------
# Checkpoint Utility
# ---------------------------------------------------------------------------

def ckpnt_to_dict(checkpoint: BaseCheckpointSaver) -> Dict:
    checkpoint_copy = deepcopy(checkpoint)

    checkpoint_copy["channel_values"]["messages"] = [
        {
            "type": type(m).__name__,
            "content": m.content,
            "name": getattr(m, "name", None),
            "id": m.id,
        }
        for m in checkpoint["channel_values"]["messages"]
    ]

    return checkpoint_copy


# ---------------------------------------------------------------------------
# Chatbot Class
# ---------------------------------------------------------------------------

load_dotenv()


class ChatBot:
    def __init__(self):

        # 🔁 Gemini setup
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",   # Update to the latest free tier model available
            temperature=0,
            google_api_key=os.getenv("GOOGLE_API_KEY"),
        )

        self.checkpoint_saver = MemorySaver()
        self.config = {"configurable": {"thread_id": 0}}

        os.makedirs("checkpoints", exist_ok=True)

    def build_graph(self):

        primary_assistant = PrimaryAssistant(self.llm)
        spending_assistant = SpendingAssistant(self.llm)
        recommendation_assistant = RecommendationAssistant(self.llm)

        builder = StateGraph(ChatbotState)

        # ---------------- Primary ----------------
        builder.add_node("primary_assistant", primary_assistant)

        builder.add_node(
            "primary_assistant_tools",
            create_tool_node_with_fallback(primary_assistant.tools),
        )

        builder.add_conditional_edges(
            "primary_assistant",
            primary_assistant.route_primary_assistant,
            [
                "enter_spending",
                "enter_recommendation",
                "primary_assistant_tools",
                END,
            ],
        )

        builder.add_edge("primary_assistant_tools", "primary_assistant")

        # ---------------- Spending ----------------
        builder.add_node(
            "enter_spending",
            create_entry_node("spending_assistant", "spending_assistant"),
        )

        builder.add_node("spending_assistant", spending_assistant)

        builder.add_edge("enter_spending", "spending_assistant")

        builder.add_node(
            "spending_assistant_tools",
            create_tool_node_with_fallback(spending_assistant.tools),
        )

        builder.add_edge("spending_assistant_tools", "spending_assistant")

        builder.add_conditional_edges(
            "spending_assistant",
            spending_assistant.route_non_primary_assistants,
            [
                "spending_assistant_tools",
                "leave_skill",
                END,
            ],
        )

        # ---------------- Recommendation ----------------
        builder.add_node(
            "enter_recommendation",
            create_entry_node("recommendation_assistant", "recommendation_assistant"),
        )

        builder.add_node("recommendation_assistant", recommendation_assistant)

        builder.add_edge("enter_recommendation", "recommendation_assistant")

        builder.add_node(
            "recommendation_assistant_tools",
            create_tool_node_with_fallback(recommendation_assistant.tools),
        )

        builder.add_edge("recommendation_assistant_tools", "recommendation_assistant")

        builder.add_conditional_edges(
            "recommendation_assistant",
            recommendation_assistant.route_non_primary_assistants,
            [
                "recommendation_assistant_tools",
                "leave_skill",
                END,
            ],
        )

        # ---------------- Leave Skill ----------------
        builder.add_node("leave_skill", pop_dialog_state)
        builder.add_edge("leave_skill", "primary_assistant")

        # ---------------- Start Routing ----------------
        builder.add_conditional_edges(
            START,
            route_to_workflow,
            [
                "primary_assistant",
                "spending_assistant",
                "recommendation_assistant",
            ],
        )

        self.graph = builder.compile(checkpointer=self.checkpoint_saver)

        self.graph.get_graph().draw_mermaid_png(
            output_file_path="chatbot_graph.png"
        )


# ---------------------------------------------------------------------------
# Run the Chatbot
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print(os.getenv("GOOGLE_API_KEY"))

    init(autoreset=True)

    chatbot = ChatBot()
    chatbot.build_graph()

    print("Chatbot initialized. Type 'exit' to end the chat.")

    while True:
        user_input = input("User: ")

        if user_input.lower() == "exit":
            print("Chatbot session ended.")
            break

        for s in chatbot.graph.stream(
            {"messages": [HumanMessage(content=user_input, name="user")]},
            config=chatbot.config,
        ):
            if "__end__" not in s:
                print("-" * 50)
                print(Fore.LIGHTMAGENTA_EX + f"Internal graph message: {s}")

            # Extract assistant message directly from stream
            for node_output in s.values():
                if isinstance(node_output, dict) and "messages" in node_output:
                    msg = node_output["messages"]

                    # In v1, this is a single AIMessage, not a list
                    if hasattr(msg, "content"):
                        bot_reply = msg.content

        if bot_reply is None:
            bot_reply = "No response generated."

        print("\n" + "-" * 50)
        print(Fore.CYAN + f"Chatbot: {bot_reply}")
        print("-" * 50 + "\n")
