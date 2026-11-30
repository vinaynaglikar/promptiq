import React from 'react';
import { Layers, Code, PenTool, GraduationCap, Microscope, Image as ImageIcon } from 'lucide-react';

export const CATEGORIES = [
  { value: 'general', label: 'General', icon: Layers, desc: 'Broad requests & queries' },
  { value: 'coding', label: 'Coding', icon: Code, desc: 'Software engineering & code' },
  { value: 'content_writing', label: 'Writing', icon: PenTool, desc: 'Articles, blogs & copy' },
  { value: 'education', label: 'Education', icon: GraduationCap, desc: 'Instruction & explanations' },
  { value: 'research', label: 'Research', icon: Microscope, desc: 'Academic review & citations' },
  { value: 'image_generation', label: 'Image prompt', icon: ImageIcon, desc: 'Descriptors & scene style' },
];

export default function CategorySelect({ value, onChange, disabled }) {
  return (
    <div className="w-full">
      <label htmlFor="category-select" className="block text-xs font-medium text-primaryText mb-2">
        Category
      </label>
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2">
        {CATEGORIES.map((cat) => {
          const Icon = cat.icon;
          const isSelected = value === cat.value;
          return (
            <button
              key={cat.value}
              type="button"
              disabled={disabled}
              onClick={() => onChange(cat.value)}
              className={`p-2.5 rounded-lg border text-left transition-colors flex flex-col justify-between ${isSelected
                  ? 'bg-elevated border-neutral-400 text-primaryText'
                  : 'bg-surface border-border text-secondaryText hover:text-primaryText hover:bg-elevated'
                } ${disabled ? 'opacity-40 cursor-not-allowed' : 'cursor-pointer'}`}
            >
              <div className="flex items-center gap-1.5 mb-1">
                <Icon
                  className="w-3.5 h-3.5 text-mutedText"
                  strokeWidth={1.5}
                />
                <span className="font-medium text-xs text-primaryText">{cat.label}</span>
              </div>
              <p className="text-[11px] text-mutedText truncate">{cat.desc}</p>
            </button>
          );
        })}
      </div>
    </div>
  );
}
