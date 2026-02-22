import json
import random
from pathlib import Path
import streamlit as st

# Make src importable
import sys
sys.path.append(str(Path(__file__).resolve().parent / "src"))

from matcher import match_intent  # noqa: E402
from logger import log_turn       # noqa: E402
from analytics import load_logs, intent_summary, fallback_rate  # noqa: E402


DATA_PATH = Path(__file__).resolve().parent / "data" / "intents.json"


def load_intents():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["intents"], data.get("meta", {})


def bot_reply(user_text: str, intents: list[dict]):
    intent, score, entities, needs_clarification = match_intent(user_text, intents)

    if intent is None:
        return {
            "intent": "fallback",
            "score": 0.0,
            "entities": {},
            "text": "Sorry — I didn’t understand. Try: order status, cancel order, refund, delivery issue, payment issue, account login."
        }

    # If intent matched but required info is missing, ask a clarification question
    if needs_clarification:
        missing = [e for e in intent.get("required_entities", []) if e not in entities]
        if "order_id" in missing:
            clar = "Please share your order ID (example: ORD12345)."
        elif "email" in missing:
            clar = "Please share the email linked to your order/account."
        else:
            clar = "Could you share a bit more detail so I can help?"

        return {
            "intent": intent["tag"],
            "score": score,
            "entities": entities,
            "text": clar
        }

    # Normal response
    response = random.choice(intent.get("responses", ["Okay."]))
    # Show extracted entities (useful for demo; later we can hide it)
    if entities:
        flat = ", ".join([f"{k}={v[0]}" for k, v in entities.items()])
        response += f"\n\n(Detected: {flat})"

    return {
        "intent": intent["tag"],
        "score": score,
        "entities": entities,
        "text": response
    }


# ---------------- UI ----------------

st.set_page_config(page_title="E-commerce Support Chatbot", page_icon="🤖", layout="centered")
st.title("🤖 E-commerce Customer Support Chatbot")
st.caption("Rule-based NLP • intent dataset (JSON) • regex entity extraction • confidence scoring")

intents, meta = load_intents()

# Session id (for logging)
if "session_id" not in st.session_state:
    st.session_state.session_id = "session_001"

# Sidebar (define mode BEFORE using it)
with st.sidebar:
    mode = st.radio("Mode", ["Chat", "Analytics"], index=0)
    st.markdown("---")
    st.subheader("Project Info")
    st.write(meta)
    st.markdown("---")
    st.write("Tips to test:")
    st.code(
        "track my order\n"
        "my order ORD12345 is late\n"
        "refund\n"
        "payment failed\n"
        "can't log in",
        language="text"
    )

# ---------------- Chat Mode ----------------
if mode == "Chat":
    # Session state for chat history
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hi! How can I help—order, refund, delivery, payment, or account?"}
        ]

    # Show chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    # Input box
    user_input = st.chat_input("Type your message…")

    if user_input:
        # Show user message
        st.session_state.messages.append({"role": "user", "content": user_input})
        log_turn(st.session_state.session_id, "user", user_input)

        with st.chat_message("user"):
            st.write(user_input)

        # Bot response
        result = bot_reply(user_input, intents)
        bot_text = result["text"]

        # Log assistant response
        log_turn(
            st.session_state.session_id,
            "assistant",
            bot_text,
            intent=result["intent"],
            confidence=result["score"]
        )

        st.session_state.messages.append({"role": "assistant", "content": bot_text})

        with st.chat_message("assistant"):
            st.write(bot_text)

            # Debug panel (great for interviews)
            with st.expander("Debug (intent & confidence)"):
                st.write({
                    "intent": result["intent"],
                    "confidence": round(result["score"], 3),
                    "entities": result["entities"]
                })

# ---------------- Analytics Mode ----------------
else:
    st.subheader("📊 Conversation Analytics")

    df = load_logs()

    if df.empty:
        st.info("No logs yet. Chat a bit first, then come back here.")
    else:
        rate = fallback_rate(df)
        st.metric("Fallback rate", f"{rate * 100:.1f}%")

        summary = intent_summary(df)
        st.write("Top intents (assistant turns):")
        st.dataframe(summary, use_container_width=True)

        st.write("Recent logs:")
        st.dataframe(df.tail(30), use_container_width=True)