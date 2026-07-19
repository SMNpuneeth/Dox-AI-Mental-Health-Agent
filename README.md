# 🧠 Dox — AI Mental Health Companion Agent

**Not a chatbot. An agent.** Dox reasons through every message using LangChain's ReAct pattern (Reason → Act → Observe) and autonomously decides when to take real action — like writing and emailing a wellness summary — without a single manual step from the user.

Built end to end: custom LangChain tool, sliding-window memory, strict safety-guardrailed prompting, a FastAPI web layer wrapped around the original CLI app without touching it, and a fully containerised Docker deployment.

> ⚠️ Dox is not a medical device and does not diagnose, prescribe, or replace professional mental healthcare. If you or someone else may be in immediate danger, contact local emergency services or a crisis hotline right away.

---

## ✨ Why this is an agent, not a chatbot

A chatbot answers what you ask. An **agent** reasons about what to do and takes action on its own.

Every message goes through a real reasoning loop — not a hardcoded `if` statement. The LLM writes out its own thought process as text, decides whether a tool is needed, and only then acts. Say *"email me a summary"* and Dox writes a structured wellness report from the actual conversation and sends it to your inbox — autonomously.

---

## 🎯 Features

- 🧠 **ReAct agent** — reasons, decides, and acts using LangChain, not hardcoded logic
- 💬 **Casual, warm GenZ tone** — feels human, not clinical, with strict formatting rules so tips always come back as clean lists, never dense paragraphs
- 🪟 **Sliding window memory** — remembers the last N turns without letting the context window grow forever
- 📧 **Autonomous email tool** — a custom LangChain `Tool` that writes and sends a wellness summary on request
- 🔁 **Retry logic** — automatically retries failed email sends instead of failing on the first flaky connection
- 🌐 **Web UI** — FastAPI backend with streaming responses, wrapping the CLI app without modifying it
- 🐳 **Fully containerised** — Docker + Docker Compose, one command to run anywhere
- 🚧 **Production-grade safety guardrails** — no diagnosis, no medication advice, immediate crisis redirection built into the system prompt

---

## 🧠 How the agent thinks — one message, step by step

```
You send a message
        ↓
Full prompt rebuilt: rules + recent history + your message
        ↓
LLM writes its reasoning as plain text
  Thought → does this need a tool, or can I respond directly?
        ↓
   No tool needed              Tool needed (e.g. "email me a summary")
        ↓                              ↓
  Final Answer                  Action: send_email_report
  (shown to you)                Action Input: your email
                                       ↓
                                Tool runs, email sent
                                       ↓
                                Observation fed back to the LLM
                                       ↓
                                Final Answer (confirms it's sent)
```

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core language |
| LangChain | ReAct agent framework |
| Groq API + LLaMA 3.3 | The reasoning brain (free tier) |
| FastAPI + Uvicorn | Web server for the browser-based UI |
| smtplib | Sends the wellness summary email via Gmail |
| python-dotenv | Secure credential management |
| Docker + Docker Compose | Containerised, one-command deployment |

---

## 📁 Project Structure

```
dox-agent/
├── app.py                 ← agent, memory, email tool, CLI chat loop
├── web/
│   ├── server.py           ← FastAPI bridge — imports app.py untouched
│   └── index.html          ← browser chat interface
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env                    ← your API keys (create this yourself)
└── .gitignore
```

---

## ⚙️ How to Run

### Option 1 — Docker Compose (recommended, one command)

Create your `.env` file first (see Environment Setup below), then:

```bash
docker compose up --build
```

Open `http://127.0.0.1:8000/`

---

### Option 2 — Docker manually

```bash
docker build -t dox-app .

docker run --rm -p 8000:8000 \
  -e GROQ_API_KEY="your_groq_api_key" \
  -e EMAIL_ADDRESS="your_gmail_address" \
  -e EMAIL_PASSWORD="your_gmail_app_password" \
  dox-app
```

---

### Option 3 — Run locally without Docker

**CLI version:**
```bash
pip install -r requirements.txt
python app.py
```
Type messages, or `quit` to exit.

**Web version:**
```bash
python web/server.py
```
Open:
- Chat UI → `http://127.0.0.1:8000/`
- Health check → `http://127.0.0.1:8000/health`
- Live context status → `http://127.0.0.1:8000/api/status`

---

## 🔑 Environment Setup

Create a `.env` file in the project root:

```
GROQ_API_KEY=your_groq_api_key
EMAIL_ADDRESS=your_gmail_address
EMAIL_PASSWORD=your_gmail_app_password
```

`EMAIL_ADDRESS` and `EMAIL_PASSWORD` are only needed for the email summary feature — chat works fine without them. `EMAIL_PASSWORD` must be a Gmail **App Password**, not your regular password.

---

## 💬 Example Conversation

```
You:  I've been super stressed about job hunting lately
Dox:  ugh that's rough, job hunting stress is so real.
      what part's hitting hardest — the waiting, the rejections,
      or just not knowing what's next?

You:  give me point wise ways to calm down before an interview
Dox:  got you, here's what actually helps:
      1. Box breathing — in 4, hold 4, out 4, hold 4, repeat for a minute
      2. Power pose for 2 min before you walk in, sounds silly but it works
      3. Write down your 3 best answers so they're fresh, not memorized
      4. Remember — they already liked your resume enough to call you

You:  send my summary to puneeth@gmail.com
Dox:  on it! sent your wellness summary to puneeth@gmail.com — check your inbox
```

---

## 🛡️ Safety & Limitations

Dox follows strict boundaries by design:

- Never diagnoses a mental health condition
- Never recommends or names specific medications or dosages
- Never claims to replace a licensed therapist or doctor
- Immediately drops the casual tone and redirects to real crisis support if a conversation sounds serious

---

## 🚀 What I Learned Building This

- The ReAct pattern — Reason, Act, Observe — and how it's really just structured text generation, not hardcoded logic
- How an `AgentExecutor` loop actually works internally, call by call
- Building a custom LangChain `Tool` from a plain Python function
- Sliding window memory management for controlling context size
- Wrapping an existing CLI app with a FastAPI web layer without modifying the original code
- Retry logic for handling flaky external services like Gmail SMTP
- Writing production-style, strictly structured system prompts with safety guardrails
- Containerising a Python AI app with Docker and Docker Compose for one-command deployment

---

## 🔮 Future Improvements

- [ ] Real token-by-token streaming using `agent_executor.astream()`
- [ ] Persistent conversation history across sessions (currently resets on restart)
- [ ] A second tool so the agent genuinely chooses between multiple actions
- [ ] Code-level crisis keyword detection as a backup safety layer alongside the prompt
- [ ] Basic rate limiting to protect the free Groq tier

---

## 👨‍💻 Author

**Puneeth Sai**
AI Engineer (Fresher) — building real agentic AI systems from scratch

GitHub: https://github.com/SMNpuneeth
