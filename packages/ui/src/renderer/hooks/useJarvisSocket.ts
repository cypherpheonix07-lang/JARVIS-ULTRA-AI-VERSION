import { useState, useEffect, useCallback, useRef } from 'react';
import { WS_URL } from '../utils/api';

type EventMsg = { [k: string]: any };

const RECONNECT_DELAY = 3000;

export function useJarvisSocket() {
  const [connected, setConnected] = useState(false);
  const [lastEvent, setLastEvent] = useState<EventMsg | null>(null);
  const socketRef = useRef<WebSocket | null>(null);

  const connect = useCallback(() => {
    if (socketRef.current?.readyState === WebSocket.OPEN) return;

    console.log('Connecting to Jarvis WebSocket...');
    const ws = new WebSocket(WS_URL);

    ws.onopen = () => {
      console.log('Jarvis WebSocket connected');
      setConnected(true);
    };

    ws.onclose = () => {
      console.log('Jarvis WebSocket disconnected');
      setConnected(false);
      setTimeout(connect, RECONNECT_DELAY);
    };

    ws.onerror = (err) => {
      console.error('Jarvis WebSocket error:', err);
      ws.close();
    };

    ws.onmessage = (m) => {
      try {
        const j = JSON.parse(m.data);
        setLastEvent(j);
      } catch (e) {
        console.error('Failed to parse WebSocket message:', e);
      }
    };

    socketRef.current = ws;
  }, []);

  useEffect(() => {
    connect();
    return () => {
      if (socketRef.current) {
        socketRef.current.onclose = null; // Prevent reconnect on cleanup
        socketRef.current.close();
      }
    };
  }, [connect]);

  return { connected, lastEvent };
}
