import React, { useState, useRef, useEffect } from 'react';
import { getCloudResponse } from '../services/openRouterService';
import { apiFetch } from '../utils/api';
import './ironhud.css'; // Reuse hud styles

export default function ChatPanel() {
  const [messages, setMessages] = useState<{ role: 'user' | 'assistant'; content: string }[]>([]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [isCloudMode, setIsCloudMode] = useState(true);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || isTyping) return;

    const userMsg = input.trim();
    setMessages((prev) => [...prev, { role: 'user', content: userMsg }]);
    setInput('');
    setIsTyping(true);

    let response = '';
    if (isCloudMode) {
      response = await getCloudResponse(userMsg);
    } else {
      const res = await apiFetch('/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt: userMsg })
      });
      response = res.ok ? res.data.response : `Sir, backend connection failed: ${res.error}`;
    }
    
    setMessages((prev) => [...prev, { role: 'assistant', content: response }]);
    setIsTyping(false);
  };

  return (
    <div className="chat-panel">
      <div className="panel-header">
        <span>UPLINK_CHAT</span>
        <div className={`mode-toggle ${isCloudMode ? 'cloud' : 'local'}`} onClick={() => setIsCloudMode(!isCloudMode)}>
          {isCloudMode ? 'CLOUD_ENABLED' : 'LOCAL_MODE'}
        </div>
      </div>
      <div className="message-list" ref={scrollRef}>
        {messages.map((m, i) => (
          <div key={i} className={`chat-message ${m.role}`}>
            <span className="msg-label">{m.role === 'user' ? 'USER' : 'JARVIS'}:</span>
            <span className="msg-content">{m.content}</span>
          </div>
        ))}
        {isTyping && <div className="typing-indicator">JARVIS IS THINKING...</div>}
      </div>
      <div className="chat-input-area">
        <input 
          type="text" 
          value={input} 
          onChange={(e) => setInput(e.target.value)} 
          onKeyDown={(e) => e.key === 'Enter' && handleSend()}
          placeholder="SEND COMMAND..."
        />
        <button onClick={handleSend} disabled={isTyping}>SEND</button>
      </div>
    </div>
  );
}
