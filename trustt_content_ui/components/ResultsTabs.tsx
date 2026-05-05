'use client';
import { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import type { GenerateResult } from '@/lib/api';

type Props = { result: GenerateResult };

type TabId = 'article' | 'cold_email' | 'linkedin_post' | 'research_brief' | 'content_plan';

const TABS: { id: TabId; label: string; description: string }[] = [
  { id: 'article', label: 'Article', description: 'Long-form thought leadership piece' },
  { id: 'cold_email', label: 'Cold Email', description: 'B2B prospect outreach' },
  { id: 'linkedin_post', label: 'LinkedIn Post', description: 'Thought leadership social content' },
  { id: 'content_plan', label: 'Content Plan', description: 'Strategy & angles' },
  { id: 'research_brief', label: 'Research Brief', description: 'Web research findings' },
];

export default function ResultsTabs({ result }: Props) {
  const [active, setActive] = useState<TabId>('article');

  function copy(content: string) {
    navigator.clipboard.writeText(content);
  }

  function download(filename: string, content: string) {
    const blob = new Blob([content], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  }

  const activeContent = result[active] || '';

  return (
    <div className="border border-gray-200 rounded-xl bg-white overflow-hidden">
      <div className="bg-green-50 border-b border-green-200 px-4 py-3 flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-green-900">✓ Generation complete</p>
          <p className="text-xs text-green-700 font-mono mt-0.5">{result.output_dir}</p>
        </div>
      </div>

      <div className="border-b border-gray-200 flex overflow-x-auto">
        {TABS.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActive(tab.id)}
            className={`px-5 py-3 text-sm font-medium whitespace-nowrap border-b-2 transition-colors ${
              active === tab.id
                ? 'border-brand-600 text-brand-700 bg-brand-50/50'
                : 'border-transparent text-gray-600 hover:text-gray-900 hover:bg-gray-50'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      <div className="px-6 py-5">
        <div className="flex items-start justify-between mb-4">
          <p className="text-sm text-gray-600">
            {TABS.find((t) => t.id === active)?.description}
          </p>
          <div className="flex gap-2">
            <button
              onClick={() => copy(activeContent)}
              className="text-xs px-3 py-1.5 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50"
            >
              Copy
            </button>
            <button
              onClick={() => download(`${active}.md`, activeContent)}
              className="text-xs px-3 py-1.5 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50"
            >
              Download
            </button>
          </div>
        </div>

        {active === 'cold_email' || active === 'linkedin_post' ? (
          <pre className="whitespace-pre-wrap font-sans text-gray-800 leading-relaxed text-[15px]">
            {activeContent}
          </pre>
        ) : (
          <div className="prose-content max-w-none">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{activeContent}</ReactMarkdown>
          </div>
        )}
      </div>
    </div>
  );
}
