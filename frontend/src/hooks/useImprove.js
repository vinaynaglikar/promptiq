import { useState } from 'react';
import { api } from '../services/api';

export function useImprove() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);

  const improve = async ({ prompt, category, target_model = 'general', evaluation_id, mode }) => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.improvePrompt({ prompt, category, target_model, evaluation_id, mode });
      setResult(data);
      return data;
    } catch (err) {
      setError(err);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  return { improve, result, loading, error };
}
