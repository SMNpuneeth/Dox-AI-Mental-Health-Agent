"""
Dox web bridge.
Imports the existing app.py (agent + chat_log) untouched, exposes /chat as NDJSON,
and serves web/index.html. Run:  python web/server.py
"""
import sys, json, pathlib
from fastapi import FastAPI
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Reuse the CLI app as-is — do not modify app.py.
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import app  # noqa: E402  -- brings in agent_executor and chat_log

app_ = FastAPI(title="Dox Web")

# Permit opening index.html from any path during dev.
app_.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=False,
    allow_methods=["*"], allow_headers=["*"],
)


class ChatIn(BaseModel):
    message: str


@app_.get("/")
def root():
    return FileResponse(pathlib.Path(__file__).parent / "index.html")


@app_.get("/health")
def health():
    return {"ok": True}


@app_.get("/api/status")
def status():
    # Live snapshot from the backend — used by the context-window bar.
    return app.get_status()


def _ndjson(payload: dict) -> bytes:
    return (json.dumps(payload) + "\n").encode("utf-8")


@app_.post("/chat")
def chat(body: ChatIn):
    user_msg = body.message.strip()
    if not user_msg:
        return StreamingResponse(iter([_ndjson({"delta": ""})]), media_type="application/x-ndjson")

    app.chat_log.append({"role": "user", "content": user_msg})

    def stream():
        # We can't stream token-by-token from AgentExecutor.invoke, so we chunk the final
        # answer into a few pieces for the same UX feel.
        try:
            result = app.agent_executor.invoke({
                "input": user_msg,
                "chat_history": app.build_recent_history(),
            })
        except Exception as e:
            yield _ndjson({"delta": f"\n\n(I'm having trouble responding. {e})", "done": True})
            return
        answer = result.get("output", "")
        app.chat_log.append({"role": "assistant", "content": answer})

        # chunk into ~40-char slices
        step = 40
        for i in range(0, len(answer), step):
            yield _ndjson({"delta": answer[i:i + step]})
        yield _ndjson({"done": True})

    return StreamingResponse(stream(), media_type="application/x-ndjson")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app_, host="127.0.0.1", port=8000, log_level="info")
