import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { Send, Calendar, Loader2, CheckCircle } from 'lucide-react';
import './ChatInterface.css';
import AppointmentConfirmation from './AppointmentConfirmation';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const ChatInterface = () => {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [appointmentDetails, setAppointmentDetails] = useState(null);
  const messagesEndRef = useRef(null);

  // Load or generate session ID and restore chat history
  useEffect(() => {
    // Try to load existing session
    const savedSessionId = localStorage.getItem('chatSessionId');
    const savedMessages = localStorage.getItem('chatMessages');
    const savedAppointment = localStorage.getItem('appointmentDetails');

    if (savedSessionId && savedMessages) {
      // Restore previous session
      setSessionId(savedSessionId);
      try {
        const parsedMessages = JSON.parse(savedMessages);
        // Convert timestamp strings back to Date objects
        const messagesWithDates = parsedMessages.map(msg => ({
          ...msg,
          timestamp: new Date(msg.timestamp)
        }));
        setMessages(messagesWithDates);
      } catch (e) {
        console.error('Error parsing saved messages:', e);
        initializeNewSession();
      }

      if (savedAppointment) {
        try {
          setAppointmentDetails(JSON.parse(savedAppointment));
        } catch (e) {
          console.error('Error parsing saved appointment:', e);
        }
      }
    } else {
      // Create new session
      initializeNewSession();
    }
  }, []);

  const initializeNewSession = () => {
    const newSessionId = `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    setSessionId(newSessionId);
    localStorage.setItem('chatSessionId', newSessionId);

    // Add welcome message
    const welcomeMessage = {
      role: 'assistant',
      content: "Hello! Welcome to HealthCare Plus Clinic. I'm here to help you schedule an appointment or answer any questions you may have about our clinic. How can I assist you today?",
      timestamp: new Date()
    };
    setMessages([welcomeMessage]);
    localStorage.setItem('chatMessages', JSON.stringify([welcomeMessage]));
  };

  // Scroll to bottom on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return;

    const userMessage = {
      role: 'user',
      content: inputMessage,
      timestamp: new Date()
    };

    // Add user message to chat
    setMessages(prev => {
      const updated = [...prev, userMessage];
      localStorage.setItem('chatMessages', JSON.stringify(updated));
      return updated;
    });
    setInputMessage('');
    setIsLoading(true);

    try {
      // Call backend API
      const response = await axios.post(`${API_URL}/api/chat`, {
        message: inputMessage,
        session_id: sessionId
      });

      const assistantMessage = {
        role: 'assistant',
        content: response.data.response,
        timestamp: new Date()
      };

      // Check if appointment was booked
      if (response.data.appointment_details) {
        setAppointmentDetails(response.data.appointment_details);
        localStorage.setItem('appointmentDetails', JSON.stringify(response.data.appointment_details));
      }

      // Add assistant response to chat
      setMessages(prev => {
        const updated = [...prev, assistantMessage];
        localStorage.setItem('chatMessages', JSON.stringify(updated));
        return updated;
      });

    } catch (error) {
      console.error('Error sending message:', error);

      const errorMessage = {
        role: 'assistant',
        content: "I apologize, but I'm having trouble connecting right now. Please try again in a moment.",
        timestamp: new Date(),
        error: true
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const formatTimestamp = (date) => {
    return date.toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  return (
    <div className="chat-container">
      <div className="chat-header">
        <div className="header-content">
          <Calendar className="header-icon" size={24} />
          <div>
            <h1>HealthCare Plus Clinic</h1>
            <p>Appointment Scheduling Assistant</p>
          </div>
        </div>
      </div>

      <div className="chat-messages">
        {messages.map((message, index) => (
          <div
            key={index}
            className={`message ${message.role} ${message.error ? 'error' : ''}`}
          >
            <div className="message-content">
              <div className="message-text">
                {message.content.split('\n').map((line, i) => (
                  <React.Fragment key={i}>
                    {line}
                    {i < message.content.split('\n').length - 1 && <br />}
                  </React.Fragment>
                ))}
              </div>
              <div className="message-timestamp">
                {formatTimestamp(message.timestamp)}
              </div>
            </div>
          </div>
        ))}

        {isLoading && (
          <div className="message assistant">
            <div className="message-content">
              <div className="typing-indicator">
                <Loader2 className="spin" size={20} />
                <span>Typing...</span>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {appointmentDetails && (
        <AppointmentConfirmation details={appointmentDetails} />
      )}

      <div className="chat-input-container">
        <div className="chat-input-wrapper">
          <textarea
            className="chat-input"
            placeholder="Type your message here..."
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            rows={1}
            disabled={isLoading}
          />
          <button
            className="send-button"
            onClick={sendMessage}
            disabled={isLoading || !inputMessage.trim()}
          >
            {isLoading ? (
              <Loader2 className="spin" size={20} />
            ) : (
              <Send size={20} />
            )}
          </button>
        </div>
        <div className="input-hint">
          Press Enter to send, Shift+Enter for new line
        </div>
      </div>
    </div>
  );
};

export default ChatInterface;
