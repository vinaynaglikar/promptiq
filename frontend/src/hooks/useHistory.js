import { useState, useEffect, useCallback } from 'react';
import { api } from '../services/api';

export function useHistory() {
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchHistory = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.getHistory(50, 0);
      setItems(data.items || []);
      setTotal(data.total || 0);
    } catch (err) {
      setError(err);
    } finally {
      setLoading(false);
    }
  }, []);

  const deleteItem = async (id) => {
    try {
      await api.deleteHistoryItem(id);
      setItems((prev) => prev.filter((item) => item.id !== id));
      setTotal((prev) => Math.max(0, prev - 1));
      return true;
    } catch (err) {
      setError(err);
      throw err;
    }
  };

  useEffect(() => {
    fetchHistory();
  }, [fetchHistory]);

  return { items, total, loading, error, refetch: fetchHistory, deleteItem };
}
