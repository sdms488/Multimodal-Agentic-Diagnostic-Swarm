import { useState, useEffect, useRef } from 'react';
import { useParams } from 'react-router-dom';
import { Send, MessageSquare } from 'lucide-react';
import { askQuestion, loadMessages, saveMessages } from '../services/api';
import { useToast } from '../context/ToastContext';
import { Button } from '../components/ui/button';
import { TextArea } from '../components/ui/input';
import { ChatMessage } from '../types';

export default function Chat() {
  const { id } = useParams<{ id?: string }>();
  const diagnosisId = id || 'default';
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);
  const toast = useToast();

  useEffect(() => {
    setMessages(loadMessages(diagnosisId));
  }, [diagnosisId]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const send = async () => {
    if (!input.trim() || loading) return;
    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: input,
      timestamp: new Date().toISOString(),
    };
    const next = [...messages, userMsg];
    setMessages(next);
    saveMessages(diagnosisId, next as unknown as Record<string, unknown>[]);
    setInput('');
    setLoading(true);

    try {
      const res = await askQuestion(diagnosisId, userMsg.content);
      const assistantMsg: ChatMessage = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: res.answer,
        timestamp: new Date().toISOString(),
        sources: res.sources,
        confidence: res.confidence,
      };
      const updated = [...next, assistantMsg];
      setMessages(updated);
      saveMessages(diagnosisId, updated as unknown as Record<string, unknown>[]);
    } catch {
      toast('Failed to get response.', { type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex h-[calc(100vh-8rem)] flex-col rounded-xl border border-border bg-card shadow-sm">
      <div className="flex items-center gap-2 border-b border-border p-4">
        <MessageSquare size={18} className="text-primary" />
        <h2 className="text-sm font-semibold text-foreground">Diagnostic Chat</h2>
      </div>

      <div className="flex-1 space-y-4 overflow-y-auto p-4">
        {messages.length === 0 && (
          <div className="flex h-full items-center justify-center text-sm text-muted-foreground">
            Start a conversation about a machine or diagnosis result.
          </div>
        )}
        {messages.map((msg) => (
          <div key={msg.id} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div
              className={`max-w-[80%] rounded-xl px-4 py-2.5 text-sm ${
                msg.role === 'user'
                  ? 'bg-primary text-primary-foreground'
                  : 'bg-secondary text-foreground'
              }`}
            >
              {msg.content}
              {msg.sources && msg.sources.length > 0 && (
                <div className="mt-2 border-t border-border/50 pt-2 text-xs text-muted-foreground">
                  Sources: {msg.sources.join(', ')}
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="rounded-xl bg-secondary px-4 py-2.5 text-sm text-muted-foreground">
              <span className="inline-flex gap-1">
                <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-primary" />
                <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-primary" style={{ animationDelay: '0.1s' }} />
                <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-primary" style={{ animationDelay: '0.2s' }} />
              </span>
            </div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      <div className="border-t border-border p-4">
        <div className="flex gap-2">
          <TextArea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                send();
              }
            }}
            placeholder="Type a message..."
            className="min-h-[44px] max-h-32 resize-none"
          />
          <Button onClick={send} disabled={loading || !input.trim()}>
            <Send size={16} />
          </Button>
        </div>
      </div>
    </div>
  );
}
