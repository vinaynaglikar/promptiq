import { describe, it, expect, vi } from 'vitest';
import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import PromptEditor from '../components/PromptEditor';

describe('PromptEditor Target AI Model Selector', () => {
  it('renders current target model and lets user switch models', () => {
    const handleTargetModelChange = vi.fn();
    render(
      <PromptEditor
        prompt="Write a REST API in Python"
        onChange={() => {}}
        onClear={() => {}}
        onEvaluate={() => {}}
        loading={false}
        targetModel="general"
        onTargetModelChange={handleTargetModelChange}
      />
    );

    const modelBtn = screen.getByRole('button', { name: /target ai model/i });
    expect(modelBtn).toHaveTextContent('Any AI');

    fireEvent.click(modelBtn);
    const claudeOption = screen.getByRole('button', { name: 'Claude' });
    fireEvent.click(claudeOption);

    expect(handleTargetModelChange).toHaveBeenCalledWith('claude');
  });
});
