import { useState } from 'react';

export function useCopy() {
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState(false);

  const copy = async (text) => {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
      } else {
        // Fallback for non-secure contexts or older browsers
        const textarea = document.createElement('textarea');
        textarea.value = text;
        textarea.style.position = 'fixed';
        textarea.style.opacity = '0';
        document.body.appendChild(textarea);
        textarea.focus();
        textarea.select();
        const success = document.execCommand('copy');
        document.body.removeChild(textarea);
        if (!success) {
          throw new Error('execCommand failed');
        }
      }
      setCopied(true);
      setError(false);
      setTimeout(() => setCopied(false), 2000);
      return true;
    } catch (err) {
      setError(true);
      setCopied(false);
      setTimeout(() => setError(false), 3000);
      return false;
    }
  };

  return { copied, error, copy };
}
