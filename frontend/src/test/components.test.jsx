import { describe, it, expect, vi } from 'vitest';
import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import ScoreGauge from '../components/ScoreGauge';
import ParameterBar from '../components/ParameterBar';
import PromptEditor from '../components/PromptEditor';
import DiffView from '../components/DiffView';
import CopyButton from '../components/CopyButton';

describe('ScoreGauge Component', () => {
  it('renders overall score and label correctly', () => {
    render(<ScoreGauge score={85} label="Excellent" />);
    expect(screen.getByText('85')).toBeInTheDocument();
    expect(screen.getByText('Excellent')).toBeInTheDocument();
    expect(screen.getByText('/ 100')).toBeInTheDocument();
  });

  it('renders delta when provided', () => {
    render(<ScoreGauge score={75} label="Good" delta={15} />);
    expect(screen.getByText('+15')).toBeInTheDocument();
  });
});

describe('ParameterBar Component', () => {
  it('renders parameter name and score', () => {
    render(<ParameterBar name="clarity" score={90} delta={10} />);
    expect(screen.getByText('Clarity')).toBeInTheDocument();
    expect(screen.getByText('90/100')).toBeInTheDocument();
    expect(screen.getByText('+10')).toBeInTheDocument();
  });
});

describe('PromptEditor Component', () => {
  it('displays character counter and triggers evaluate', () => {
    const handleEvaluate = vi.fn();
    const handleChange = vi.fn();
    render(
      <PromptEditor
        prompt="Write a poem"
        onChange={handleChange}
        onClear={() => {}}
        onEvaluate={handleEvaluate}
        loading={false}
      />
    );

    expect(screen.getByText('12 / 5000')).toBeInTheDocument();
    const btn = screen.getByRole('button', { name: /evaluate prompt/i });
    fireEvent.click(btn);
    expect(handleEvaluate).toHaveBeenCalledTimes(1);
  });
});

describe('DiffView Component', () => {
  it('renders additions and removals correctly', () => {
    const diff = [
      { type: 'equal', text: 'Task: ' },
      { type: 'removed', text: 'old text ' },
      { type: 'added', text: 'new improved text ' },
    ];
    render(
      <DiffView
        diff={diff}
        improvedPrompt="Task: new improved text"
        changes={[{ type: 'added_role', description: 'Added a role' }]}
        placeholders={['[TEST_PLACEHOLDER]']}
      />
    );

    expect(screen.getByText('old text')).toBeInTheDocument();
    expect(screen.getByText('new improved text')).toBeInTheDocument();
    expect(screen.getByText('Added a role')).toBeInTheDocument();
    expect(screen.getByText('[TEST_PLACEHOLDER]')).toBeInTheDocument();
  });
});

describe('CopyButton Component', () => {
  it('renders copy button and allows clicking', () => {
    render(<CopyButton text="Test copy prompt" />);
    const btn = screen.getByRole('button', { name: /copy improved prompt/i });
    expect(btn).toBeInTheDocument();
  });
});
