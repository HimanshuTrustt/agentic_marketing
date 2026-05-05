import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'TRUSTT Content Engine',
  description: 'Agentic content generation for banking executives',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen antialiased">
        <header className="border-b border-gray-200 bg-white">
          <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-lg bg-brand-600 flex items-center justify-center text-white font-bold">
                T
              </div>
              <div>
                <h1 className="font-bold text-gray-900">TRUSTT Content Engine</h1>
                <p className="text-xs text-gray-500">Agentic content for banking executives</p>
              </div>
            </div>
            <div className="text-sm text-gray-500">
              Banking · Fintech · CXO/CFO Audience
            </div>
          </div>
        </header>
        <main>{children}</main>
      </body>
    </html>
  );
}
