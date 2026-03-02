import { useState } from "react";

const SESSION_ID = "session-1";

function App() {
  const [input, setInput] = useState("");
  const [chat, setChat] = useState([]);

  async function sendMessage() {
    if (!input.trim()) return;

    const msg = input;
    setChat(prev => [...prev, { role: "You", text: msg }]);
    setInput("");

    const res = await fetch("http://127.0.0.1:8000/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        session_id: SESSION_ID,
        message: msg
      })
    });

    const data = await res.json();
    setChat(prev => [...prev, { role: "Agent", text: data.response }]);
  }

  function handleKey(e) {
    if (e.key === "Enter") sendMessage();
  }

  return (
    <div style={{ padding: 20 }}>
      <h2>AI Agent Chat</h2>

      <div style={{ minHeight: 300, border: "1px solid #ccc", padding: 10 }}>
        {chat.map((m, i) => (
          <div key={i}><b>{m.role}:</b> {m.text}</div>
        ))}
      </div>

      <input
        value={input}
        onChange={e => setInput(e.target.value)}
        onKeyDown={handleKey}
        placeholder="Type message and press Enter"
        style={{ width: "80%" }}
      />
      <button onClick={sendMessage}>Send</button>
    </div>
  );
}

export default App;