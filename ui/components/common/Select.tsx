import React, { ChangeEvent } from 'react';

export interface Option {
  value: string;
  label: string;
}

export interface SelectProps {
  value: string;
  onChange: (value: string) => void;
  options: string[] | Option[];
  placeholder: string;
  className?: string;
}

export const Select: React.FC<SelectProps> = ({ 
  value, 
  onChange, 
  options, 
  placeholder, 
  className = '' 
}) => {
  const handleChange = (e: ChangeEvent<HTMLSelectElement>) => {
    onChange(e.target.value);
  };

  return (
    <select
      value={value}
      onChange={handleChange}
      className={`p-2 border rounded block w-full ${className}`}
    >
      <option value="">{placeholder}</option>
      {options.map(option => {
        const value = typeof option === 'string' ? option : option.value;
        const label = typeof option === 'string' ? option : option.label;
        return (
          <option key={value} value={value}>{label}</option>
        );
      })}
    </select>
  );
}; 