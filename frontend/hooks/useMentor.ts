'use client';

import { useState, useCallback } from 'react';
import { useRouter } from 'next/navigation';
import { ChatMessageType } from '@/types/mentor';
import { sendMentorMessage } from '@/services/mentor';
import { isAuthenticated } from '@/services/auth';

export function useMentor() {
  const router = useRouter();

  const [messages, setMessages] = useState<ChatMessageType[]>([
    {
      sender: 'ai',
      text: "Hello! I'm your AI Placement Coach. Ask me about your preparation strategy, target company, DSA topics, HR questions, or anything placement-related.",
    },
  ]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [suggestions, setSuggestions] = useState<string[]>([]);

  const handleSend = useCallback(async () => {
    const text = input.trim();
    if (!text) return;

    if (!isAuthenticated()) {
      router.push('/login');
      return;
    }

    setInput('');
    setError(null);
    setSuggestions([]);
    setMessages((prev) => [...prev, { sender: 'user', text }]);
    setIsTyping(true);

    try {
      const res = await sendMentorMessage(text);
      setMessages((prev) => [...prev, { sender: 'ai', text: res.reply }]);
      setSuggestions(res.suggested_actions ?? []);
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Failed to get AI response.';
      if (msg.includes('401')) {
        router.push('/login');
        return;
      }
      setError(msg);
      setMessages((prev) => [
        ...prev,
        { sender: 'ai', text: 'Sorry, I could not process your request right now. Please try again.' },
      ]);
    } finally {
      setIsTyping(false);
    }
  }, [input, router]);

  return { messages, input, setInput, handleSend, isTyping, error, suggestions };
}
