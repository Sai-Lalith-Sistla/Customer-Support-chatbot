"""
LangGraph State Definition

The ChatbotState object maintains:

1. messages      -> Full conversation history (user + assistants)
2. user_info     -> Optional user metadata
3. dialog_state  -> Stack tracking which assistant currently owns the dialog

The dialog_state behaves like a stack:
- Push assistant name when entering a workflow
- Pop when leaving a workflow
"""

from typing import Annotated, TypedDict, Literal, Optional
from langgraph.graph.message import AnyMessage, add_messages


# ---------------------------------------------------------------------------
# Dialog Stack Updater
# ---------------------------------------------------------------------------

def update_dialog_stack(
    left: list[str],
    right: Optional[str]
) -> list[str]:
    """
    Push or pop the dialog state stack.

    - If right is None -> no change
    - If right == "pop" -> remove last assistant
    - Otherwise -> push new assistant
    """
    if right is None:
        return left

    if right == "pop":
        return left[:-1]

    return left + [right]


# ---------------------------------------------------------------------------
# Chatbot State
# ---------------------------------------------------------------------------

class ChatbotState(TypedDict):
    """
    Custom state object for LangGraph.

    Fields:
    -------
    messages:
        Conversation history stored as LangGraph AnyMessage objects.
        add_messages ensures new messages are appended automatically.

    user_info:
        Optional string containing user metadata.

    dialog_state:
        Stack that tracks which assistant currently controls the dialog.
        Updated dynamically using update_dialog_stack.
    """

    messages: Annotated[list[AnyMessage], add_messages]

    user_info: str

    dialog_state: Annotated[
        list[Literal["primary", "spending", "recommendation"]],
        update_dialog_stack,
    ]
