import React, { useState, useRef, useEffect } from 'react';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import styles from './index.module.css';

interface ChatMessage {
  id: string;
  type: 'user' | 'bot';
  content: string;
  sources?: Array<{
    file_path: string;
    chapter: string;
    title: string;
  }>;
  timestamp: Date;
}

interface ChatResponse {
  answer: string;
  sources: Array<{
    file_path: string;
    chapter: string;
    title: string;
  }>;
  context_count: number;
}

const RAGChatbot: React.FC = () => {
  const { siteConfig } = useDocusaurusContext();
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: '1',
      type: 'bot',
      content: 'Hello! I\'m your textbook assistant. I can answer questions about Physical AI & Humanoid Robotics based on the content in this book. What would you like to know?',
      timestamp: new Date(),
    },
  ]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isExpanded, setIsExpanded] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // API endpoint configuration - uses Docusaurus custom fields
  const API_BASE_URL = (siteConfig.customFields?.apiBaseUrl as string) || 'https://physical-ai-rag-chatbot-07bb3566a9ff.herokuapp.com';

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    if (isExpanded && inputRef.current) {
      inputRef.current.focus();
    }
  }, [isExpanded]);

  const generateId = () => Math.random().toString(36).substr(2, 9);

  const handleSendMessage = async () => {
    if (!inputValue.trim() || isLoading) return;

    const userMessage: ChatMessage = {
      id: generateId(),
      type: 'user',
      content: inputValue,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      const response = await fetch(`${API_BASE_URL}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question: inputValue }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data: ChatResponse = await response.json();

      const botMessage: ChatMessage = {
        id: generateId(),
        type: 'bot',
        content: data.answer,
        sources: data.sources,
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      
      const errorMessage: ChatMessage = {
        id: generateId(),
        type: 'bot',
        content: 'Sorry, I encountered an error while processing your question. Please make sure the backend API is running and try again.',
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  const renderSources = (sources?: Array<{ file_path: string; chapter: string; title: string }>) => {
    if (!sources || sources.length === 0) return null;

    return (
      <div className={styles.sources}>
        <div className={styles.sourcesTitle}>Sources:</div>
        <div className={styles.sourcesList}>
          {sources.map((source, index) => (
            <div key={index} className={styles.source}>
              <span className={styles.sourceChapter}>{source.chapter}</span>
              <span className={styles.sourceTitle}>
                {source.title || source.file_path.replace('.md', '')}
              </span>
            </div>
          ))}
        </div>
      </div>
    );
  };

  if (!isExpanded) {
    return (
      <div className={styles.chatbotToggle}>
        <button
          className={styles.toggleButton}
          onClick={() => setIsExpanded(true)}
          aria-label="Open chatbot"
        >
          <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
            <path d="M20 2H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h4v3c0 .6.4 1 1 1h.5c.3 0 .5-.1.7-.3L14.5 18H20c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm-7 12h-2v-2h2v2zm0-4h-2V6h2v4z"/>
          </svg>
          Ask the Textbook
        </button>
      </div>
    );
  }

  return (
    <div className={styles.chatbotContainer}>
      <div className={styles.chatbotHeader}>
        <div className={styles.headerTitle}>
          <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" className={styles.headerIcon}>
            <path d="M20 2H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h4v3c0 .6.4 1 1 1h.5c.3 0 .5-.1.7-.3L14.5 18H20c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm-7 12h-2v-2h2v2zm0-4h-2V6h2v4z"/>
          </svg>
          Textbook Assistant
        </div>
        <button
          className={styles.closeButton}
          onClick={() => setIsExpanded(false)}
          aria-label="Close chatbot"
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
            <path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/>
          </svg>
        </button>
      </div>

      <div className={styles.messagesContainer}>
        {messages.map((message) => (
          <div key={message.id} className={`${styles.message} ${styles[message.type]}`}>
            <div className={styles.messageContent}>
              <div className={styles.messageText}>{message.content}</div>
              {renderSources(message.sources)}
            </div>
            <div className={styles.messageTime}>
              {formatTime(message.timestamp)}
            </div>
          </div>
        ))}
        {isLoading && (
          <div className={`${styles.message} ${styles.bot}`}>
            <div className={styles.messageContent}>
              <div className={styles.loadingIndicator}>
                <div className={styles.loadingDots}>
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
                Searching the textbook...
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className={styles.inputContainer}>
        <input
          ref={inputRef}
          type="text"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Ask a question about the textbook..."
          className={styles.messageInput}
          disabled={isLoading}
        />
        <button
          onClick={handleSendMessage}
          disabled={!inputValue.trim() || isLoading}
          className={styles.sendButton}
          aria-label="Send message"
        >
          <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
            <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
          </svg>
        </button>
      </div>

      <div className={styles.disclaimer}>
        This assistant only answers based on the textbook content. Responses are generated from the book chapters.
      </div>
    </div>
  );
};

export default RAGChatbot;