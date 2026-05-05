'use client';
import { useEffect, useState } from 'react';
import type { ConfigResponse } from '@/lib/api';
import { fetchConfig } from '@/lib/api';

export type FormValues = {
  topic: string;
  audience: string;
  provider: string;
  model: string;
};

type Props = {
  onSubmit: (values: FormValues) => void;
  isRunning: boolean;
};

export default function GenerationForm({ onSubmit, isRunning }: Props) {
  const [config, setConfig] = useState<ConfigResponse | null>(null);
  const [configError, setConfigError] = useState<string | null>(null);
  const [topic, setTopic] = useState('');
  const [audience, setAudience] = useState('CFO');
  const [provider, setProvider] = useState('anthropic');
  const [model, setModel] = useState('');

  useEffect(() => {
    fetchConfig()
      .then((c) => {
        setConfig(c);
        const defaultProvider = c.providers[0]?.id || 'anthropic';
        setProvider(defaultProvider);
        setModel(c.providers[0]?.models[0]?.id || '');
      })
      .catch((e) => setConfigError(String(e)));
  }, []);

  // When provider changes, reset model to the first available
  useEffect(() => {
    if (!config) return;
    const p = config.providers.find((x) => x.id === provider);
    if (p && p.models.length > 0) {
      setModel(p.models[0].id);
    }
  }, [provider, config]);

  const currentModels =
    config?.providers.find((p) => p.id === provider)?.models || [];

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!topic.trim()) return;
    onSubmit({ topic: topic.trim(), audience, provider, model });
  }

  if (configError) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-xl p-4 text-red-800 text-sm">
        <strong>Cannot reach the backend.</strong>
        <br />
        Make sure the FastAPI server is running on port 8000:
        <code className="block bg-red-100 mt-2 px-2 py-1 rounded">
          cd trustt_content_engine &amp;&amp; uvicorn server:app --port 8000
        </code>
        <p className="mt-2 text-xs opacity-70">{configError}</p>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      {config && !config.company_context_ready && (
        <div className="bg-amber-50 border border-amber-200 rounded-xl p-3 text-amber-900 text-sm">
          ⚠ Company context still has placeholders. Edit{' '}
          <code className="bg-amber-100 px-1.5 py-0.5 rounded">
            context/trustt_company_context.md
          </code>{' '}
          before generating, or outputs will be generic.
        </div>
      )}

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1.5">
          Topic
        </label>
        <input
          type="text"
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          placeholder="e.g. AI-driven compliance automation for banks"
          disabled={isRunning}
          className="w-full px-4 py-2.5 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500 focus:border-transparent disabled:bg-gray-50 disabled:text-gray-500"
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1.5">
            Target Audience
          </label>
          <select
            value={audience}
            onChange={(e) => setAudience(e.target.value)}
            disabled={isRunning}
            className="w-full px-3 py-2.5 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500 disabled:bg-gray-50"
          >
            {(config?.audiences || []).map((a) => (
              <option key={a.id} value={a.id}>
                {a.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1.5">
            Provider
          </label>
          <select
            value={provider}
            onChange={(e) => setProvider(e.target.value)}
            disabled={isRunning}
            className="w-full px-3 py-2.5 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500 disabled:bg-gray-50"
          >
            {(config?.providers || []).map((p) => (
              <option key={p.id} value={p.id}>
                {p.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1.5">
            Model
          </label>
          <select
            value={model}
            onChange={(e) => setModel(e.target.value)}
            disabled={isRunning}
            className="w-full px-3 py-2.5 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500 disabled:bg-gray-50"
          >
            {currentModels.map((m) => (
              <option key={m.id} value={m.id}>
                {m.label}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="flex items-center justify-between pt-2">
        <p className="text-xs text-gray-500">
          The agent will research the web (news, Reddit, blogs), then write an article, cold email, and LinkedIn post.
        </p>
        <button
          type="submit"
          disabled={isRunning || !topic.trim() || !config}
          className="px-6 py-2.5 bg-brand-600 hover:bg-brand-700 text-white font-medium rounded-lg disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {isRunning ? 'Generating...' : 'Generate Content'}
        </button>
      </div>
    </form>
  );
}
