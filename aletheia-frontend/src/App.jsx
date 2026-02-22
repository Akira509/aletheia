import { useState, useEffect, useRef } from "react";
import { Send, Trash2 } from "lucide-react";
import "./App.css";

function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [phase, setPhase] = useState("chat");
  const [researchTopic, setResearchTopic] = useState("");
  const [conversationId] = useState(() => `conv_${Date.now()}`);

  const chatEndRef = useRef(null);

  // Load conversation history on mount
  useEffect(() => {
    loadConversationHistory();
  }, []);

  // Auto-scroll
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  // Load chat history from localStorage
  const loadConversationHistory = () => {
    try {
      const stored = localStorage.getItem(`chat_history_${conversationId}`);
      
      if (stored) {
        const history = JSON.parse(stored);
        setMessages(history);
        console.log("Loaded chat history");
      } else {
        // No history found, set welcome message
        setMessages([
          {
            role: "assistant",
            content: `Hi 👋 I'm **ALETHEIA**.

You can chat with me normally — greetings, questions, anything 😊

🔬 If you want **deep academic research**, just type **research**.
I'll then ask for:
• the topic  
• the mode to use  

### Modes explained:
⚡ **fast** - Quick, concise response  
📚 **research** - Structured academic research with sources & analysis  
✨ **reflect** - Polished, refined, high-quality final answer`
          }
        ]);
      }
    } catch (error) {
      console.log("No previous conversation found, starting fresh");
      setMessages([
        {
          role: "assistant",
          content: `Hi 👋 I'm **ALETHEIA**.

You can chat with me normally — greetings, questions, anything 😊

🔬 If you want **deep academic research**, just type **research**.
I'll then ask for:
• the topic  
• the mode to use  

### Modes explained:
⚡ **fast** → Quick, concise response  
📚 **research** → Structured academic research with sources & analysis  
✨ **reflect** → Polished, refined, high-quality final answer`
        }
      ]);
    }
  };

  // Save chat history to localStorage
  const saveConversationHistory = (newMessages) => {
    try {
      localStorage.setItem(
        `chat_history_${conversationId}`,
        JSON.stringify(newMessages)
      );
      console.log("Chat history saved");
    } catch (error) {
      console.error("Failed to save chat history:", error);
    }
  };

  // Add message and save to storage
  const addMessage = (role, content) => {
    setMessages((prev) => {
      const newMessages = [...prev, { role, content }];
      saveConversationHistory(newMessages);
      return newMessages;
    });
  };

  // Clear conversation history
  const clearHistory = () => {
    try {
      localStorage.removeItem(`chat_history_${conversationId}`);
    } catch (error) {
      console.error("Failed to clear history:", error);
    }
    
    setMessages([
      {
        role: "assistant",
        content: `Hi 👋 I'm **ALETHEIA**.

You can chat with me normally — greetings, questions, anything 😊

🔬 If you want **deep academic research**, just type **research**.
I'll then ask for:
• the topic  
• the mode to use  

### Modes explained:
⚡ **fast** → Quick, concise response  
📚 **research** → Structured academic research with sources & analysis  
✨ **reflect** → Polished, refined, high-quality final answer`
      }
    ]);
    setPhase("chat");
    setResearchTopic("");
    console.log("Chat history cleared");
  };

  // Get conversation context for API (last 10 messages)
  const getConversationContext = () => {
    return messages
      .slice(-10) // Last 10 messages for context
      .map(msg => ({
        role: msg.role,
        content: msg.content
      }));
  };

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const userText = input.trim();
    setInput("");
    addMessage("user", userText);

    const lower = userText.toLowerCase();

    // 1. Detect research intent 
    if (phase === "chat" && lower.includes("research")) {
      addMessage("assistant", "Great 🔬 What is the research topic?");
      setPhase("awaiting_topic");
      return;
    }

    // 2. Capture research topic 
    if (phase === "awaiting_topic") {
      setResearchTopic(userText);
      addMessage(
        "assistant",
        `Nice choice 👍  
Now choose a mode:

⚡ **fast** - quick overview  
📚 **research** - deep academic analysis  
✨ **reflect** - refined final output  

Just type: fast / research / reflect`
      );
      setPhase("awaiting_mode");
      return;
    }

    // 3. Capture mode & call research backend
    if (phase === "awaiting_mode") {
      const mode = lower;
      if (!["fast", "research", "reflect"].includes(mode)) {
        addMessage(
          "assistant",
          "Please choose one: **fast**, **research**, or **reflect** 🙂"
        );
        return;
      }

      setLoading(true);

      try {
        console.log("Sending research request:", {
          prompt: researchTopic,
          mode,
          is_research: true,
          context: getConversationContext()
        });

        const res = await fetch("http://127.0.0.1:8000/query", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            prompt: researchTopic,
            mode,
            is_research: true,
            conversation_history: getConversationContext()
          })
        });

        console.log("Response status:", res.status);

        if (!res.ok) {
          throw new Error(`Server returned ${res.status}`);
        }

        const data = await res.json();
        console.log("Response data:", data);

        const answer = data.final_answer || data.answer || "No response received.";
        addMessage("assistant", answer);

      } catch (err) {
        console.error("Research error:", err);
        addMessage("assistant", `Something went wrong: ${err.message}\n\nPlease check:\n• Backend is running on port 8000\n• CORS is configured\n• Network tab in browser DevTools`);
      }

      setPhase("chat");
      setResearchTopic("");
      setLoading(false);
      return;
    }

    // 4. Normal conversational chat 
    setLoading(true);

    try {
      console.log("Sending chat request:", userText);

      const res = await fetch("http://127.0.0.1:8000/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          prompt: userText,
          is_research: false,
          conversation_history: getConversationContext()
        })
      });

      if (!res.ok) {
        throw new Error(`Server returned ${res.status}`);
      }

      const data = await res.json();
      console.log("Chat response:", data);

      const answer = data.answer || data.final_answer || "No response received.";
      addMessage("assistant", answer);

    } catch (err) {
      console.error("Chat error:", err);
      addMessage("assistant", `I ran into an issue: ${err.message}`);
    }

    setLoading(false);
  };

  return (
    <div className="chat-wrapper">
      <div className="chat-header">
        <h2>ALETHEIA</h2>
        <button 
          className="clear-btn" 
          onClick={clearHistory}
          title="Clear conversation history"
        >
          <Trash2 size={18} />
          Clear Chat
        </button>
      </div>

      <div className="chat-container">
        {messages.map((msg, i) => (
          <div key={i} className={`message ${msg.role}`}>
            {msg.content}
          </div>
        ))}

        {loading && (
          <div className="message assistant thinking">
            Thinking…
          </div>
        )}

        <div ref={chatEndRef} />
      </div>

      <div className="input-bar">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type your message…"
          rows={1}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              sendMessage();
            }
          }}
        />

        <button
          className="send-btn"
          onClick={sendMessage}
          disabled={loading}
          title="Send"
        >
          <Send size={24} />
        </button>
      </div>
    </div>
  );
}

export default App;