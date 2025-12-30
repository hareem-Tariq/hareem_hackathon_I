import React from 'react';
import RAGChatbot from '../components/RAGChatbot';

// This component will inject the chatbot globally
const GlobalChatbot: React.FC = () => {
  return <RAGChatbot />;
};

export default GlobalChatbot;