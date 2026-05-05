'use client';
import { useEffect, useRef } from 'react';

export type LogEntry = {
  timestamp: string;
  message: string;
  kind: 'info' | 'progress' | 'error' | 'done' | 'start';
};

type Props = {
  entries: LogEntry[];
  isRunning: boolean;
};

const KIND_STYLES: Record<LogEntry['kind'], string> = {
  info: 'text-gray-600',
  progress: 'text-gray-800',
  error: 'text-red-600',
  done: 'text-green-700 font-medium',
  start: 'text-brand-600 font-medium',
};

export default function ProgressLog({ entries, isRunning }: Props) {
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [entries]);

  if (entries.length === 0 && !isRunning) {
    return null;
  }

  return (
    <div className="border border-gray-200 rounded-xl overflow-hidden bg-gray-900">
      <div className="bg-gray-800 px-4 py-2 flex items-center justify-between">
        <span className="text-xs font-medium text-gray-300 uppercase tracking-wider">
          Live Progress
        </span>
        {isRunning && (
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-green-400 animate-pulse" />
            <span className="text-xs text-gray-300">Running</span>
          </div>
        )}
      </div>
      <div
        ref={scrollRef}
        className="p-4 max-h-72 overflow-y-auto font-mono text-xs space-y-1"
      >
        {entries.map((e, i) => (
          <div key={i} className="flex gap-3">
            <span className="text-gray-500 shrink-0">{e.timestamp}</span>
            <span className={KIND_STYLES[e.kind]}>{e.message}</span>
          </div>
        ))}
        {isRunning && entries.length === 0 && (
          <div className="text-gray-400">Connecting…</div>
        )}
      </div>
    </div>
  );
}
