'use client';

import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import { ChatHeader } from '@/components/mentor/ChatHeader';
import { ChatMessages } from '@/components/mentor/ChatMessages';
import { ChatInput } from '@/components/mentor/ChatInput';
import { useMentor } from '@/hooks/useMentor';

export default function MentorPage() {
  const {
    messages,
    input,
    setInput,
    handleSend,
  } = useMentor();

  return (
    <div className="flex min-h-screen bg-slate-950">
      <Sidebar />

      <div className="flex-1 flex flex-col min-w-0">
        <Navbar />

        <main className="p-6 flex flex-col flex-1 h-[calc(100vh-4rem)]">

          <ChatHeader />

          <ChatMessages messages={messages} />

          <ChatInput
            input={input}
            setInput={setInput}
            handleSend={handleSend}
          />

        </main>
      </div>
    </div>
  );
}