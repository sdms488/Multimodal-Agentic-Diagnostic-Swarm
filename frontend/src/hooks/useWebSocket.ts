import { useEffect, useRef, useCallback, useState } from 'react';

type WebSocketState = 'connecting' | 'open' | 'closing' | 'closed';

export function useWebSocket(url: string) {
  const wsRef = useRef<WebSocket | null>(null);
  const [state, setState] = useState<WebSocketState>('closed');
  const [lastMessage, setLastMessage] = useState<string | null>(null);
  const listenersRef = useRef<((data: unknown) => void)[]>([]);

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;
    setState('connecting');
    const ws = new WebSocket(url);
    wsRef.current = ws;

    ws.onopen = () => setState('open');
    ws.onclose = () => setState('closed');
    ws.onerror = () => setState('closed');
    ws.onmessage = (event) => {
      setLastMessage(event.data);
      listenersRef.current.forEach((fn) => {
        try {
          fn(JSON.parse(event.data));
        } catch {
          fn(event.data);
        }
      });
    };
  }, [url]);

  const disconnect = useCallback(() => {
    if (wsRef.current) {
      setState('closing');
      wsRef.current.close();
      wsRef.current = null;
      setState('closed');
    }
  }, []);

  const send = useCallback((data: string | object) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(typeof data === 'string' ? data : JSON.stringify(data));
    }
  }, []);

  const addEventListener = useCallback((fn: (data: unknown) => void) => {
    listenersRef.current.push(fn);
    return () => {
      listenersRef.current = listenersRef.current.filter((l) => l !== fn);
    };
  }, []);

  useEffect(() => {
    connect();
    return disconnect;
  }, [connect, disconnect]);

  return { state, lastMessage, send, addEventListener, connect, disconnect };
}
