'use client';
import { useState } from 'react';
import GenerationForm, { type FormValues } from '@/components/GenerationForm';
import ProgressLog, { type LogEntry } from '@/components/ProgressLog';
import ResultsTabs from '@/components/ResultsTabs';
import { streamGenerate, type GenerateResult } from '@/lib/api';

export default function HomePage() {
  const [isRunning, setIsRunning] = useState(false);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [result, setResult] = useState<GenerateResult | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  function timestamp() {
    return new Date().toTimeString().slice(0, 8);
  }

  function appendLog(message: string, kind: LogEntry['kind'] = 'progress') {
    setLogs((prev) => [...prev, { timestamp: timestamp(), message, kind }]);
  }

  async function handleSubmit(values: FormValues) {
    setIsRunning(true);
    setLogs([]);
    setResult(null);
    setErrorMsg(null);

    try {
      const stream = streamGenerate({
        topic: values.topic,
        audience: values.audience,
        provider: values.provider,
        model: values.model,
      });

      for await (const evt of stream) {
        switch (evt.event) {
          case 'start':
            appendLog(
              `Started: provider=${evt.data.provider}, model=${evt.data.model}`,
              'start'
            );
            break;
          case 'progress':
            appendLog(evt.data.message || JSON.stringify(evt.data), 'progress');
            break;
          case 'result':
            setResult(evt.data as GenerateResult);
            appendLog('All content generated', 'done');
            break;
          case 'error':
            appendLog(evt.data.message || 'Unknown error', 'error');
            setErrorMsg(evt.data.message || 'Unknown error');
            break;
          case 'done':
            appendLog('Stream closed', 'info');
            break;
        }
      }
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      appendLog(msg, 'error');
      setErrorMsg(msg);
    } finally {
      setIsRunning(false);
    }
  }

  return (
    <div className="max-w-5xl mx-auto px-6 py-10 space-y-8">
      <div>
        <h2 className="text-3xl font-bold text-gray-900 mb-2">
          Generate Banking Content
        </h2>
        <p className="text-gray-600">
          The agent researches the web, then writes a long-form article, cold email, and LinkedIn post — all branded for TRUSTT and tailored to bank executives.
        </p>
      </div>

      <div className="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm">
        <GenerationForm onSubmit={handleSubmit} isRunning={isRunning} />
      </div>

      <ProgressLog entries={logs} isRunning={isRunning} />

      {errorMsg && !isRunning && !result && (
        <div className="bg-red-50 border border-red-200 rounded-xl p-4 text-red-800 text-sm">
          <strong>Error:</strong> {errorMsg}
        </div>
      )}

      {result && <ResultsTabs result={result} />}
    </div>
  );
}
