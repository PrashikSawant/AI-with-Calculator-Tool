"""
app.py
Day 22 - AI with Calculator Tool (Function/Tool Calling)

The 4-step loop:
1. Send user's question + a description of available tools to Groq
2. Groq decides: answer directly, OR ask to call a tool
3. If it wants a tool, WE run the real Python function
4. We send the real result back to Groq, which writes the final answer
"""

import os
import json
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

from calculator import calculate

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# This describes our calculator function to the AI - name, what it does,
# and what arguments it expects. The AI reads this to decide WHEN and HOW to call it.
tools = [
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluates a basic math expression and returns the result. Use this for ANY math calculation instead of guessing the answer yourself.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "A math expression to evaluate, e.g. '23 * 47' or '(100 - 20) / 4'",
                    }
                },
                "required": ["expression"],
            },
        },
    }
]

# Maps tool name -> actual Python function to run
available_functions = {
    "calculate": calculate,
}


def ask_ai(user_question: str) -> str:
    """Runs the full tool-calling loop and returns the AI's final answer."""

    messages = [{"role": "user", "content": user_question}]

    # Step 1: Send question + available tools to Groq
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        tools=tools,
        tool_choice="auto",  # let the model decide if it needs a tool
    )

    response_message = response.choices[0].message
    tool_calls = response_message.tool_calls

    # Step 2: Check if the model wants to call a tool
    if not tool_calls:
        # No tool needed - model answered directly
        return response_message.content

    # Step 3: Model wants to call one or more tools - actually run them
    messages.append(response_message)  # add the model's tool request to history

    for tool_call in tool_calls:
        function_name = tool_call.function.name
        function_args = json.loads(tool_call.function.arguments)

        function_to_call = available_functions[function_name]
        function_result = function_to_call(**function_args)

        # Add the REAL result back into the conversation
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "name": function_name,
            "content": function_result,
        })

    # Step 4: Send the real tool result back to Groq so it can write the final answer
    final_response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
    )

    return final_response.choices[0].message.content


# --- Streamlit UI ---
st.set_page_config(page_title="Day 22 - Calculator Tool", page_icon="🧮")
st.title("🧮 Day 22 — AI with Calculator Tool")
st.caption("Ask a math question, a general question, or both mixed together.")

user_input = st.text_input("Ask something:", placeholder="What is 847 times 392, and what is the capital of France?")

if st.button("Ask"):
    if user_input.strip() == "":
        st.warning("Please type a question first.")
    else:
        with st.spinner("Thinking..."):
            answer = ask_ai(user_input)
        st.write("**Answer:**")
        st.write(answer)