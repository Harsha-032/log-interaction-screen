import React, { useState, useRef, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { Bot, Send } from 'lucide-react';
import { addMessage, setLoading } from '../store/chatSlice';
import { updateMultipleFields } from '../store/interactionSlice';
import axios from 'axios';

const Chat = () => {
  const [input, setInput] = useState('');
  const dispatch = useDispatch();
  const { messages, isLoading } = useSelector((state) => state.chat);
  const formState = useSelector((state) => state.interaction);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  useEffect(() => {
    const handleSetChatInput = (e) => setInput(e.detail);
    window.addEventListener('setChatInput', handleSetChatInput);
    return () => window.removeEventListener('setChatInput', handleSetChatInput);
  }, []);

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMessage = input.trim();
    dispatch(addMessage({ role: 'user', text: userMessage }));
    setInput('');
    dispatch(setLoading(true));

    try {
      const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      const response = await axios.post(`${apiUrl}/api/chat`, {
        message: userMessage,
        current_state: formState
      });

      const { ai_message, form_updates } = response.data;
      
      let aiRole = 'assistant-success';
      if (ai_message.toLowerCase().includes('error') || ai_message.toLowerCase().includes('sorry, the name was actually')) {
          aiRole = 'assistant-success';
      }

      dispatch(addMessage({ role: aiRole, text: ai_message }));
      
      if (form_updates && Object.keys(form_updates).length > 0) {
        dispatch(updateMultipleFields(form_updates));
      }

    } catch (error) {
      console.error("Error communicating with AI backend", error);
      dispatch(addMessage({ role: 'assistant-error', text: "Sorry, I encountered an error communicating with the server." }));
    } finally {
      dispatch(setLoading(false));
    }
  };

  // Helper to safely render the markdown-like strong tags from the AI
  const renderMessageText = (text) => {
    if (text.includes('**')) {
      const parts = text.split('**');
      return (
        <span>
          {parts.map((part, i) => i % 2 === 1 ? <strong key={i}>{part}</strong> : part)}
        </span>
      );
    }
    return text;
  };

  return (
    <div className="chat-panel">
      <div className="chat-header">
        <div className="chat-header-title">
          <Bot size={20} />
          <span>AI Assistant</span>
        </div>
        <div className="chat-header-subtitle">
          Log Interaction details here via chat
        </div>
      </div>
      
      <div className="chat-messages">
        {messages.map((msg, index) => {
            let msgClass = msg.role;
            if (index === 0 && msg.role === 'assistant') {
                msgClass = 'assistant-welcome';
            }
            return (
              <div key={msg.id} className={`message ${msgClass}`}>
                {renderMessageText(msg.text)}
              </div>
            );
        })}
        {isLoading && (
          <div className="message assistant-welcome" style={{display: 'flex', gap: '4px', alignItems: 'center'}}>
            <div className="dot" style={{width: '6px', height: '6px', backgroundColor: '#3b82f6', borderRadius: '50%', animation: 'bounce 1.4s infinite ease-in-out both'}}></div>
            <div className="dot" style={{width: '6px', height: '6px', backgroundColor: '#3b82f6', borderRadius: '50%', animation: 'bounce 1.4s infinite ease-in-out both', animationDelay: '0.2s'}}></div>
            <div className="dot" style={{width: '6px', height: '6px', backgroundColor: '#3b82f6', borderRadius: '50%', animation: 'bounce 1.4s infinite ease-in-out both', animationDelay: '0.4s'}}></div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form className="chat-input-container" onSubmit={handleSend}>
        <textarea 
          className="chat-input" 
          placeholder="Describe Interaction..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={isLoading}
          rows="2"
          style={{ resize: 'none', fontFamily: 'inherit' }}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault();
              handleSend(e);
            }
          }}
        />
        <button type="submit" className="send-button-pill" disabled={isLoading || !input.trim()}>
          <span style={{fontWeight: '700', fontSize: '1rem', marginRight: '2px'}}>A</span>
          <span>Log</span>
        </button>
      </form>
    </div>
  );
};

export default Chat;
