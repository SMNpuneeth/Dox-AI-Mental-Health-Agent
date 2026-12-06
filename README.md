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
- 🌐 **Web UI** — FastAPI backend with streaming responses (NDJSON), wrapping the CLI app without modifying it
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

| Technology | Version | Purpose |
|---|---|---|
| Python | 3.11 / 3.12 | Core language (see note below on 3.14) |
| LangChain | 0.3.27 | ReAct agent framework |
| LangChain-Groq | 0.3.2 | Groq provider for the LLM |
| Groq API + LLaMA 3.3 70B | — | The reasoning brain (free tier) |
| FastAPI | 0.139.2 | Web server for the browser-based UI |
| Uvicorn | 0.51.0 (`[standard]`) | ASGI server that runs FastAPI |
| smtplib | stdlib | Sends the wellness summary email via Gmail |
| python-dotenv | 1.2.2 | Secure credential management |
| Docker + Docker Compose | — | Containerised, one-command deployment |

> ⚠️ **Pinned to `langchain 0.3.x` on purpose.** LangChain 1.x moved `create_react_agent`, `AgentExecutor`, `Tool`, and `PromptTemplate` into a separate `langchain-classic` extra. Bumping `langchain` without changing `app.py` will break the project. Don't remove the `==0.3.27` pin unless you're also updating the agent code.
>
> ⚠️ **Python 3.14 is not supported locally.** `langchain 0.3.27` does not publish cp314 wheels on PyPI, so `pip install -r requirements.txt` will fail on Python 3.14. The Docker image uses `python:3.11-slim`, which works. For local dev, use Python 3.11 or 3.12.

---

## 📁 Project Structure

```
Dox-AI-Mental-Health-Agent/
├── app.py                 ← agent, memory, email tool, CLI chat loop
├── web/
│   ├── server.py           ← FastAPI bridge — imports app.py untouched
│   └── index.html          ← browser chat interface
├── Dockerfile              ← python:3.11-slim, runs web/server.py
├── docker-compose.yml      ← one-command local stack with .env passthrough
├── requirements.txt        ← pinned direct deps (langchain 0.3.x stack)
├── .env                    ← your API keys (gitignored)
└── .gitignore
```

---

## ⚙️ How to Run

### Prerequisites

- Python **3.11** or **3.12** (NOT 3.14 — see Tech Stack note)
- A Groq API key from [console.groq.com](https://console.groq.com/) (free tier is fine)
- *(Optional)* A Gmail address + Gmail **App Password** for the email summary feature

### 1) Get the code

```bash
git clone https://github.com/SMNpuneeth/Dox-AI-Mental-Health-Agent.git
cd Dox-AI-Mental-Health-Agent
```

### 2) Create a virtual environment

```bash
# Windows (py launcher picks the version)
py -3.12 -m venv venv
venv\Scripts\activate

# macOS / Linux
python3.12 -m venv venv
source venv/bin/activate
```

### 3) Install dependencies

```bash
pip install -r requirements.txt
```

### 4) Set up `.env`

A `.env` file already exists at the project root with the keys below. Edit it with your own values:

```
GROQ_API_KEY=your_groq_api_key
EMAIL_ADDRESS=your_gmail_address
EMAIL_PASSWORD=your_gmail_app_password
```

`EMAIL_ADDRESS` and `EMAIL_PASSWORD` are only needed for the email summary feature — chat works fine without them. `EMAIL_PASSWORD` must be a Gmail **App Password**, not your regular password.

### 5) Run it

**CLI version (terminal chat):**
```bash
python app.py
```
Type messages, or `quit` to exit.

**Web version (browser UI):**
```bash
python web/server.py
```
Open:
- Chat UI → `http://127.0.0.1:8000/`
- Health check → `http://127.0.0.1:8000/health`
- Live context status → `http://127.0.0.1:8000/api/status`

**Docker (recommended — handles the Python version for you):**
```bash
docker compose up --build
```
Open `http://127.0.0.1:8000/`

To pass the env vars into a manual `docker run` instead:
```bash
docker build -t dox-app .

docker run --rm -p 8000:8000 \
  -e GROQ_API_KEY="your_groq_api_key" \
  -e EMAIL_ADDRESS="your_gmail_address" \
  -e EMAIL_PASSWORD="your_gmail_app_password" \
  dox-app
```

---

## 🌐 Web API

| Method | Path | Purpose |
|---|---|---|
| `GET`  | `/`            | Serves the chat UI (`web/index.html`) |
| `GET`  | `/health`      | Liveness check — returns `{"ok": true}` |
| `GET`  | `/api/status`  | Live snapshot of the conversation memory: `{history_len, max_history, context_used, context_cap}` |
| `POST` | `/chat`        | Body `{"message": "..."}`. Returns NDJSON: a series of `{"delta": "..."}` chunks followed by `{"done": true}`. The full reply is also appended to the shared `chat_log`, so the web layer and CLI share memory. |

Note: `/chat` is **not** real token-by-token streaming. `AgentExecutor.invoke` is blocking, so `web/server.py` waits for the final answer and then chunks it into ~40-char slices for a similar feel. Real streaming is on the roadmap.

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
- Why version-pinning matters — and how a single unpinned `langchain` can break a project when the major version moves APIs around

---

## 🔮 Future Improvements

- [ ] Real token-by-token streaming using `agent_executor.astream()` (currently `/chat` chunks the final answer)
- [ ] Persistent conversation history across sessions (currently resets on restart)
- [ ] A second tool so the agent genuinely chooses between multiple actions
- [ ] Code-level crisis keyword detection as a backup safety layer alongside the prompt
- [ ] Basic rate limiting to protect the free Groq tier
- [ ] Tests — currently validated manually; would benefit from a unit-test layer around the email tool and memory module

---

## 👨‍💻 Author

**Puneeth Sai**
AI Engineer (Fresher) — building real agentic AI systems from scratch

GitHub: https://github.com/SMNpuneeth
