import { useState } from 'react';
import { api } from '../services/api';

export function useEvaluate() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);

  const evaluate = async (prompt, category, targetModel = 'general') => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.evaluatePrompt(prompt, category, targetModel);
      setResult(data);
      return data;
    } catch (err) {
      setError(err);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const clear = () => {
    setResult(null);
    setError(null);
  };

  return { evaluate, clear, result, loading, error };
}
