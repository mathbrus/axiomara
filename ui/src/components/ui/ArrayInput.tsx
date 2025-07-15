'use client';

import React, { useState, useEffect } from 'react';
import { Input } from './Input';

interface ArrayInputProps {
  value: (string | number)[];
  onChange: (value: (string | number)[]) => void;
  placeholder?: string;
  itemType?: 'string' | 'number';
  className?: string;
  disabled?: boolean;
}

export const ArrayInput: React.FC<ArrayInputProps> = ({
  value = [],
  onChange,
  placeholder = 'Enter item',
  itemType = 'string',
  className = '',
  disabled = false,
}) => {
  const [items, setItems] = useState<string[]>([]);

  // Sync with external value
  useEffect(() => {
    setItems(value.map(String));
  }, [value]);

  const handleItemChange = (index: number, itemValue: string) => {
    const newItems = [...items];
    newItems[index] = itemValue;
    setItems(newItems);

    // Convert to proper type and update parent
    const convertedItems = newItems.map(item => {
      if (itemType === 'number') {
        return parseFloat(item) || 0;
      }
      return item;
    });
    onChange(convertedItems);
  };

  const addItem = () => {
    const newItems = [...items, ''];
    setItems(newItems);
    onChange([...value, itemType === 'number' ? 0 : '']);
  };

  const removeItem = (index: number) => {
    const newItems = items.filter((_, i) => i !== index);
    setItems(newItems);
    const newValue = value.filter((_, i) => i !== index);
    onChange(newValue);
  };

  const moveItem = (fromIndex: number, toIndex: number) => {
    const newItems = [...items];
    const [movedItem] = newItems.splice(fromIndex, 1);
    newItems.splice(toIndex, 0, movedItem);
    setItems(newItems);

    const newValue = [...value];
    const [movedValue] = newValue.splice(fromIndex, 1);
    newValue.splice(toIndex, 0, movedValue);
    onChange(newValue);
  };

  return (
    <div className={`space-y-2 ${className}`}>
      {items.map((item, index) => (
        <div key={index} className="flex items-center space-x-2">
          <Input
            type={itemType === 'string' ? 'text' : itemType}
            value={item}
            onChange={(newValue) => handleItemChange(index, newValue)}
            placeholder={`${placeholder} ${index + 1}`}
            className="flex-1"
            disabled={disabled}
          />

          <div className="flex space-x-1">
            {index > 0 && (
              <button
                type="button"
                onClick={() => moveItem(index, index - 1)}
                disabled={disabled}
                className="px-2 py-1 text-gray-600 hover:text-gray-800 text-sm font-medium disabled:opacity-50"
                title="Move up"
              >
                ↑
              </button>
            )}

            {index < items.length - 1 && (
              <button
                type="button"
                onClick={() => moveItem(index, index + 1)}
                disabled={disabled}
                className="px-2 py-1 text-gray-600 hover:text-gray-800 text-sm font-medium disabled:opacity-50"
                title="Move down"
              >
                ↓
              </button>
            )}

            <button
              type="button"
              onClick={() => removeItem(index)}
              disabled={disabled}
              className="px-2 py-1 text-red-600 hover:text-red-800 text-sm font-medium disabled:opacity-50"
              title="Remove item"
            >
              ×
            </button>
          </div>
        </div>
      ))}

      <button
        type="button"
        onClick={addItem}
        disabled={disabled}
        className="px-3 py-1 text-blue-600 hover:text-blue-800 text-sm font-medium border border-blue-300 rounded hover:bg-blue-50 disabled:opacity-50 disabled:cursor-not-allowed"
      >
        + Add Item
      </button>
    </div>
  );
};
