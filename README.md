# Real-Time Poll Rooms (FastAPI)

## Features
✅ Create polls with multiple options  
✅ Shareable poll link  
✅ Real-time vote updates using WebSockets  
✅ SQLite persistence  
✅ Anti-abuse mechanisms  

---

## Anti-Abuse Mechanisms
1. **IP-based voting restriction**
   - Prevents multiple votes from the same IP.
   - Limitation: Users can bypass using VPN.

2. **Unique constraint in database**
   - Ensures one vote per poll per IP.
   - Protects against duplicate submissions.

---

## Setup Instructions

### 1. Install dependencies
```
pip install -r requirements.txt
```

### 2. Run the server
```
uvicorn main:app --reload
```

### 3. Open API docs
Go to:
```
http://127.0.0.1:8000/docs
```

You can create polls and test voting directly.

---

## Deployment
Deploy easily on:

- Render
- Railway
- Fly.io
- AWS

Run:
```
uvicorn main:app --host 0.0.0.0 --port 8000
```

---

## Edge Cases Handled
- Poll must have at least 2 options.
- Duplicate voting prevented.
- Poll persistence via SQLite.

---

## Future Improvements
- Authentication
- Better anti-bot protection
- Poll expiration
- UI with React
