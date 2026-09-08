'use client';

import { useEffect, useRef } from 'react';
import { ChatMessage } from './ChatMessage';
import { TypingAnimation } from './TypingAnimation';
import { ChatMessageType } from '@/types/mentor';

interface ChatMessagesProps {
  messages: ChatMessageType[];
  isTyping: boolean;
}

export function ChatMessages({ messages, isTyping }: ChatMessagesProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  return (
    <div className="flex-1 overflow-y-auto space-y-4 py-4 px-1">
      {messages.map((msg, i) => (
        <ChatMessage key={i} message={msg} />
      ))}
      {isTyping && (
        <div className="flex items-start gap-3">
          <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-indigo-500 to-purple-600 flex items-center justify-center shrink-0">
            <span className="text-xs text-white font-bold">AI</span>
          </div>
          <div className="glass-card border border-slate-700/60 rounded-2xl rounded-tl-sm">
            <TypingAnimation />
          </div>
        </div>
      )}
      <div ref={bottomRef} />
    </div>
  );
}
