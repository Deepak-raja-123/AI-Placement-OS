'use client';

import { useState } from 'react';

export function useMentor() {
  const [messages, setMessages] = useState([
    {
      sender: 'ai',
      text:
        'Hello Alex! I am your AI Placement Coach. How can I help you today? You can ask me to evaluate your target company, plan your daily study schedule, or explain DSA concepts.',
    },
  ]);

  const [input, setInput] = useState('');

  const handleSend = () => {
    if (!input.trim()) return;

    setMessages((prev) => [
      ...prev,
      {
        sender: 'user',
        text: input,
      },
      {
        sender: 'ai',
        text: `Analyzing your query regarding "${input}"... Let me personalize recommendations based on your target company Zoho.`,
      },
    ]);

    setInput('');
  };

  return {
    messages,
    input,
    setInput,
    handleSend,
  };
}