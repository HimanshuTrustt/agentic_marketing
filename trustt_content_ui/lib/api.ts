export const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000';

export type ProviderModel = { id: string; label: string };
export type Provider = { id: string; label: string; models: ProviderModel[] };
export type Audience = { id: string; label: string };

export type ConfigResponse = {
  providers: Provider[];
  audiences: Audience[];
  company_context_ready: boolean;
};

export type GenerateRequest = {
  topic: string;
  audience: string;
  provider: string;
  model?: string;
  skip_research?: boolean;
};

export type GenerateResult = {
  run_id: string;
  output_dir: string;
  research_brief: string;
  content_plan: string;
  article: string;
  cold_email: string;
  linkedin_post: string;
};

export async function fetchConfig(): Promise<ConfigResponse> {
  const res = await fetch(`${API_BASE}/api/config`, { cache: 'no-store' });
  if (!res.ok) throw new Error(`Failed to load config: ${res.status}`);
  return res.json();
}

/**
 * Stream a generation run via Server-Sent Events.
 * Returns an async iterator over SSE events.
 */
export async function* streamGenerate(
  req: GenerateRequest
): AsyncGenerator<{ event: string; data: any }> {
  const res = await fetch(`${API_BASE}/api/generate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(req),
  });

  if (!res.ok || !res.body) {
    const text = await res.text().catch(() => '');
    throw new Error(`Generate failed: ${res.status} ${text}`);
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    // Parse SSE messages (separated by double newline)
    let idx;
    while ((idx = buffer.indexOf('\n\n')) !== -1) {
      const block = buffer.slice(0, idx);
      buffer = buffer.slice(idx + 2);

      const lines = block.split('\n');
      let event = 'message';
      let dataLines: string[] = [];

      for (const line of lines) {
        if (line.startsWith(':')) continue; // comment / heartbeat
        if (line.startsWith('event:')) {
          event = line.slice(6).trim();
        } else if (line.startsWith('data:')) {
          dataLines.push(line.slice(5).trim());
        }
      }

      if (dataLines.length === 0) continue;
      try {
        const data = JSON.parse(dataLines.join('\n'));
        yield { event, data };
      } catch {
        yield { event, data: { raw: dataLines.join('\n') } };
      }
    }
  }
}
