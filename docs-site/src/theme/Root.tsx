import React from 'react';
import { useLocation } from '@docusaurus/router';
import RAGChatbot from '@site/src/components/RAGChatbot';

interface RootProps {
  children: React.ReactNode;
}

// Root component wrapper to add global chatbot
export default function Root({ children }: RootProps): JSX.Element {
  const location = useLocation();
  
  // Don't render floating chatbot on the dedicated chat page
  const showChatbot = location.pathname !== '/chat';

  return (
    <>
      {children}
      {showChatbot && <RAGChatbot />}
    </>
  );
}