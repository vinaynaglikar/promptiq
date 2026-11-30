import { useState, useEffect } from 'react';
import { api } from '../services/api';

export function useHealth() {
  const [health, setHealth] = useState({
    online: false,
    ollamaAvailable: false,
    ollamaModel: 'llama3.2:3b',
    loading: true,
  });

  const check = async () => {
    try {
      const data = await api.getHealth();
      setHealth({
        online: data.status === 'ok',
        ollamaAvailable: data.ollama?.available || false,
        ollamaModel: data.ollama?.model || 'llama3.2:3b',
        loading: false,
      });
    } catch {
      setHealth({
        online: false,
        ollamaAvailable: false,
        ollamaModel: 'llama3.2:3b',
        loading: false,
      });
    }
  };

  useEffect(() => {
    check();
    const interval = setInterval(check, 10000);
    return () => clearInterval(interval);
  }, []);

  return { ...health, refetch: check };
}
