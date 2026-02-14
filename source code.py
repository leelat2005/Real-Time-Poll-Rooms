
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import sqlite3
import uuid

app = FastAPI()

def get_db():
    conn = sqlite3.connect("polls.db", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

conn = get_db()

# Create tables
conn.execute("""
CREATE TABLE IF NOT EXISTS polls (
    id TEXT PRIMARY KEY,
    question TEXT
)
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS options (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    poll_id TEXT,
    option_text TEXT,
    votes INTEGER DEFAULT 0
)
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS voters (
    poll_id TEXT,
    voter_ip TEXT,
    UNIQUE(poll_id, voter_ip)
)
""")

conn.commit()

class Poll(BaseModel):
    question: str
    options: list[str]

connections = {}

@app.post("/create_poll")
def create_poll(poll: Poll):
    if len(poll.options) < 2:
        raise HTTPException(status_code=400, detail="At least two options required")
    
    poll_id = str(uuid.uuid4())
    conn.execute("INSERT INTO polls (id, question) VALUES (?, ?)", (poll_id, poll.question))
    
    for option in poll.options:
        conn.execute(
            "INSERT INTO options (poll_id, option_text) VALUES (?, ?)",
            (poll_id, option)
        )
    
    conn.commit()
    return {"poll_link": f"/poll/{poll_id}"}

@app.get("/poll/{poll_id}")
def get_poll(poll_id: str):
    poll = conn.execute("SELECT * FROM polls WHERE id=?", (poll_id,)).fetchone()
    if not poll:
        raise HTTPException(status_code=404, detail="Poll not found")
    
    options = conn.execute("SELECT * FROM options WHERE poll_id=?", (poll_id,)).fetchall()
    return {
        "question": poll["question"],
        "options": [dict(o) for o in options]
    }

@app.post("/vote/{option_id}")
def vote(option_id: int, poll_id: str, voter_ip: str):
    # Anti-abuse: one vote per IP
    exists = conn.execute(
        "SELECT * FROM voters WHERE poll_id=? AND voter_ip=?",
        (poll_id, voter_ip)
    ).fetchone()

    if exists:
        raise HTTPException(status_code=403, detail="You already voted")

    conn.execute(
        "UPDATE options SET votes = votes + 1 WHERE id=?",
        (option_id,)
    )
    conn.execute(
        "INSERT INTO voters (poll_id, voter_ip) VALUES (?, ?)",
        (poll_id, voter_ip)
    )
    conn.commit()

    # Broadcast update
    if poll_id in connections:
        results = conn.execute(
            "SELECT option_text, votes FROM options WHERE poll_id=?",
            (poll_id,)
        ).fetchall()

        for ws in connections[poll_id]:
            try:
                ws.send_json([dict(r) for r in results])
            except:
                pass

    return {"message": "Vote recorded"}

@app.websocket("/ws/{poll_id}")
async def websocket_endpoint(websocket: WebSocket, poll_id: str):
    await websocket.accept()

    if poll_id not in connections:
        connections[poll_id] = []

    connections[poll_id].append(websocket)

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        connections[poll_id].remove(websocket)
