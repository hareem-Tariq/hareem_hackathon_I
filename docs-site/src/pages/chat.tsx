import React from 'react';
import Layout from '@theme/Layout';
import RAGChatbot from '../components/RAGChatbot';
import styles from './chat.module.css';

export default function Chat(): JSX.Element {
  return (
    <Layout
      title="Chat with Textbook"
      description="Ask questions about Physical AI & Humanoid Robotics using our AI assistant"
    >
      <div className={styles.chatPage}>
        <div className={styles.header}>
          <h1>Chat with the Textbook</h1>
          <p>
            Ask questions about Physical AI & Humanoid Robotics. The AI assistant
            will answer based only on the content from this textbook.
          </p>
        </div>
        
        <div className={styles.chatContainer}>
          <RAGChatbot />
        </div>
        
        <div className={styles.instructions}>
          <h3>How to use:</h3>
          <ul>
            <li>Ask specific questions about topics covered in the textbook</li>
            <li>The assistant will only answer from the book content - no external knowledge</li>
            <li>If the answer isn't in the book, you'll get "I don't know based on this book."</li>
            <li>Try questions like: "What is physical AI?" or "How does bipedal locomotion work?"</li>
          </ul>
        </div>
      </div>
    </Layout>
  );
}