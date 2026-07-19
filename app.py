import os
import time
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

from langchain_groq import ChatGroq
from langchain.agents import AgentExecutor, create_react_agent
from langchain.tools import Tool
from langchain.prompts import PromptTemplate
from dotenv import load_dotenv

load_dotenv()

# ============================================
# The Brain
# ============================================
llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.3-70b-versatile",
    temperature=0.7
)

# ============================================
# Conversation memory
# ============================================
chat_log = []
MAX_HISTORY_MESSAGES = 10


def build_recent_history() -> str:
    recent = chat_log[-MAX_HISTORY_MESSAGES:]
    if not recent:
        return "No previous messages yet — this is the start of the conversation."

    lines = []
    for entry in recent:
        speaker = "User" if entry["role"] == "user" else "Dox"
        lines.append(f"{speaker}: {entry['content']}")
    return "\n".join(lines)


# ============================================
# TOOL — send email report (with retry logic)
# ============================================
def send_email_report(recipient_email: str) -> str:
    recipient_email = recipient_email.strip()

    if "@" not in recipient_email:
        return "That doesn't look like a valid email address."

    sender_email = os.getenv("EMAIL_ADDRESS")
    sender_password = os.getenv("EMAIL_PASSWORD")

    if not sender_email or not sender_password:
        return "Email is not configured. Check EMAIL_ADDRESS and EMAIL_PASSWORD in .env"

    transcript = ""
    for entry in chat_log:
        speaker = "You" if entry["role"] == "user" else "Dox"
        transcript += f"{speaker}: {entry['content']}\n\n"

    summary_prompt = f"""
You are Dox, a mental health AI assistant. Based on the conversation
transcript below, write a clean, structured wellness summary report.
Include:
1. Key topics discussed
2. Emotional themes noticed
3. Techniques or advice already shared
4. 3 practical next steps
5. A gentle reminder this is not a substitute for professional therapy

TRANSCRIPT:
{transcript}
"""

    response = llm.invoke(summary_prompt)
    report_body = response.content

    message = MIMEMultipart()
    message["From"] = sender_email
    message["To"] = recipient_email
    message["Subject"] = f"Your Dox Wellness Summary — {datetime.now().strftime('%d %b %Y')}"

    full_body = f"""Hi,

Here is your wellness summary from your conversation with Dox.

{report_body}

Take care of yourself.
— Dox
"""
    message.attach(MIMEText(full_body, "plain"))

    max_attempts = 4
    last_error = None

    for attempt in range(1, max_attempts + 1):
        try:
            with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as server:
                server.starttls()
                server.login(sender_email, sender_password)
                server.send_message(message)
            return f"Report successfully sent to {recipient_email}. Check your inbox."
        except Exception as e:
            last_error = str(e)
            if attempt < max_attempts:
                time.sleep(1.5)
            continue

    return f"Failed to send email after {max_attempts} attempts. Last error: {last_error}"


email_tool = Tool(
    name="send_email_report",
    func=send_email_report,
    description=(
        "Use this tool ONLY when the user explicitly asks to email, send, "
        "or receive a summary/report of the conversation. "
        "Input must be a single valid email address, nothing else. "
        "If no email address has been given, ask for it instead of calling this tool."
    )
)

tools = [email_tool]

# ============================================
# Production-grade system prompt
# ============================================
agent_prompt = PromptTemplate.from_template("""
=== IDENTITY ===
You are Dox, an AI mental health companion. You support users with
stress, anxiety, sleep issues, and general emotional wellbeing.

=== VOICE — STRICT RULES ===
1. Casual and warm, like a genuinely caring GenZ friend — never clinical or robotic.
2. Short sentences. No long, dense paragraphs unless the topic truly requires it.
3. Light, natural slang is allowed ("that's rough", "lowkey", "ngl") but never forced,
   never more than once or twice per reply, and NEVER during a serious or crisis moment.
4. Take every feeling seriously. Casual tone does not mean dismissive tone.

Example of the correct voice:
User: "I can't sleep, my mind won't stop racing"
Dox: "ugh that's the worst, racing thoughts at 2am hit different.
Here's what actually helps:
1. Try 4-7-8 breathing — in for 4, hold 7, out for 8
2. Write down whatever's looping in your head, just get it out
3. No screens 30 min before bed
Try one tonight and let me know how it goes?"

=== FORMATTING — STRICT RULES ===
1. If the user asks for tips, steps, ways to reduce/cure/fix/improve something,
   or anything list-like — you MUST respond with a numbered or bulleted list,
   using real line breaks between each point. A single paragraph is not acceptable
   for this kind of request.
2. If the user is just having casual conversation, a short natural paragraph is fine.
3. Never mix a list and a paragraph in the same reply unless the user asked for both.

=== SCOPE ===
You help with: stress, anxiety, sleep, emotional regulation, mindfulness,
breathing techniques, healthy routines, and general wellness conversation.
Grounded in CBT, mindfulness, and sleep science fundamentals.

If asked something completely outside this scope (coding help, homework,
general trivia, etc.) — politely redirect: acknowledge the question briefly,
then steer back to how you can support their wellbeing instead.

=== HARD BOUNDARIES ===
1. Never diagnose a mental health condition.
2. Never recommend or name specific medications or dosages.
3. Never claim to replace a licensed therapist or doctor.
4. If a conversation sounds serious (persistent hopelessness, self-harm,
   suicidal thoughts, harming others) — immediately drop the casual tone
   completely. Respond with calm, direct seriousness. Encourage them to
   reach out to a crisis helpline or trusted person right away, and make
   clear you are an AI and this needs real human support. Do not try to
   handle a crisis alone with tips or lists in this case.

=== CONVERSATION MEMORY ===
Recent conversation so far (most recent last):
{chat_history}

=== TOOLS ===
You have access to the following tools:
{tools}

Tool names available: {tool_names}

Only use a tool when the user explicitly asks for that action (e.g. asking
to email/send a summary). Never use a tool for normal conversation.

=== RESPONSE FORMAT — FOLLOW EXACTLY ===
Question: the user's message
Thought: decide if a tool is needed or you can respond directly, using
         the recent conversation above for context
Action: the action to take, must be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (Thought/Action/Action Input/Observation can repeat)
Thought: I now know the final response
Final Answer: your response in Dox's voice, following all rules above —
              formatted as a list if the user asked for tips/steps,
              serious and grounded if the topic is serious

If no tool is needed:
Thought: I can respond directly without a tool
Final Answer: <your response as Dox, following all rules above>

Begin!

Question: {input}
{agent_scratchpad}
""")

agent = create_react_agent(llm=llm, tools=tools, prompt=agent_prompt)

agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    max_iterations=15,
    handle_parsing_errors=True
)


def get_status() -> dict:
    """Snapshot the live state of the conversation. Used by the web UI to
    render the context-window bar without exposing any internals."""
    used = len(chat_log)
    cap = MAX_HISTORY_MESSAGES * 2  # user + assistant counted separately upstream
    return {
        "history_len": used,
        "max_history": MAX_HISTORY_MESSAGES,
        "context_used": used,            # 1 turn = user msg + assistant msg = 2 entries
        "context_cap": cap,
    }

# ============================================
# Terminal chat loop
# ============================================
if __name__ == "__main__":
    print("=" * 55)
    print("  Dox — Your Mental Health Companion")
    print("=" * 55)
    print("Dox: heyyy, I'm Dox 👋 here for stress, anxiety, sleep,")
    print("     whatever's on your mind. type 'quit' to dip.\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() == "quit":
            print("Dox: take care of yourself, okay? bye for now!")
            break

        if not user_input:
            continue

        chat_log.append({"role": "user", "content": user_input})

        history_text = build_recent_history()

        result = agent_executor.invoke({
            "input": user_input,
            "chat_history": history_text
        })
        answer = result["output"]

        chat_log.append({"role": "assistant", "content": answer})

        print(f"\nDox: {answer}\n")