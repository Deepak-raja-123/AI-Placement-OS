'use client';

import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import { ChatHeader } from '@/components/mentor/ChatHeader';
import { ChatMessages } from '@/components/mentor/ChatMessages';
import { ChatInput } from '@/components/mentor/ChatInput';
import { SuggestionCard } from '@/components/mentor/SuggestionCard';
import { useMentor } from '@/hooks/useMentor';

export default function MentorPage() {
  const { messages, input, setInput, handleSend, isTyping, error, suggestions } = useMentor();

  return (
    <div className="flex min-h-screen bg-slate-950">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Navbar />
        <main className="p-6 flex flex-col flex-1 overflow-hidden" style={{ height: 'calc(100vh - 4rem)' }}>
          <ChatHeader />

          {error && (
            <div className="mb-3 px-4 py-2 rounded-xl border border-red-500/30 bg-red-500/10 text-xs text-red-400">
              {error}
            </div>
          )}

          <ChatMessages messages={messages} isTyping={isTyping} />

          <SuggestionCard suggestions={suggestions} onSelect={(t) => setInput(t)} />

          <ChatInput
            input={input}
            setInput={setInput}
            handleSend={handleSend}
            isLoading={isTyping}
          />
        </main>
      </div>
    </div>
  );
}
