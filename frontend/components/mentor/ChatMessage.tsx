'use client';

import { Bot, User } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { ChatMessageType } from '@/types/mentor';

interface ChatMessageProps {
  message: ChatMessageType;
}

export function ChatMessage({ message }: ChatMessageProps) {
  const isAI = message.sender === 'ai';

  return (
    <div className={`flex gap-3 ${isAI ? 'justify-start' : 'justify-end'}`}>
      {isAI && (
        <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-indigo-500 to-purple-600 flex items-center justify-center shrink-0 shadow-md">
          <Bot className="w-4 h-4 text-white" />
        </div>
      )}
      <div
        className={`max-w-[75%] px-4 py-3 rounded-2xl text-sm leading-relaxed ${
          isAI
            ? 'bg-slate-800/70 border border-slate-700/60 text-slate-200 rounded-tl-sm'
            : 'gradient-button text-white rounded-tr-sm'
        }`}
      >
        {isAI ? (
          <div className="markdown-message">
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              components={{
                a: ({ href, children, ...props }) => (
                  <a
                    href={href}
                    target="_blank"
                    rel="noreferrer"
                    className="text-indigo-300 underline underline-offset-2 hover:text-indigo-200"
                    {...props}
                  >
                    {children}
                  </a>
                ),
                p: ({ children }) => <p className="mb-3 last:mb-0">{children}</p>,
                ul: ({ children }) => <ul className="list-disc pl-5 mb-3 space-y-1">{children}</ul>,
                ol: ({ children }) => <ol className="list-decimal pl-5 mb-3 space-y-1">{children}</ol>,
                li: ({ children }) => <li className="leading-relaxed">{children}</li>,
                h1: ({ children }) => <h1 className="text-lg font-semibold text-white mt-4 mb-2">{children}</h1>,
                h2: ({ children }) => <h2 className="text-base font-semibold text-white mt-4 mb-2">{children}</h2>,
                h3: ({ children }) => <h3 className="text-sm font-semibold text-white mt-3 mb-2">{children}</h3>,
                strong: ({ children }) => <strong className="font-semibold text-white">{children}</strong>,
                em: ({ children }) => <em className="italic text-slate-100">{children}</em>,
                code: ({ className, children, ...props }: React.HTMLAttributes<HTMLElement>) => {
                  const value = String(children ?? '');
                  const isInline = !className || !className.includes('language-');

                  if (isInline) {
                    return (
                      <code
                        className="rounded bg-slate-900/80 px-1.5 py-0.5 font-mono text-[0.82em] text-indigo-200"
                        {...props}
                      >
                        {value}
                      </code>
                    );
                  }

                  return (
                    <code className={className} {...props}>
                      {value}
                    </code>
                  );
                },
                pre: ({ children }) => (
                  <pre className="overflow-x-auto rounded-xl bg-slate-950/80 p-3 my-3 border border-slate-700/60">
                    {children}
                  </pre>
                ),
                blockquote: ({ children }) => (
                  <blockquote className="border-l-2 border-indigo-400 pl-3 italic text-slate-300 my-3">
                    {children}
                  </blockquote>
                ),
              }}
            >
              {message.text || ''}
            </ReactMarkdown>
          </div>
        ) : (
          <span>{message.text}</span>
        )}
      </div>
      {!isAI && (
        <div className="w-8 h-8 rounded-full bg-slate-700 flex items-center justify-center shrink-0">
          <User className="w-4 h-4 text-slate-300" />
        </div>
      )}
    </div>
  );
}
