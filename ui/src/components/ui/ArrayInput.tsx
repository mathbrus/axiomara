'use client';

import React, { useState, useEffect } from 'react';
import { Input } from './Input';

interface ArrayInputProps {
  value: (string | number)[];
  onChange: (value: (string | number)[]) => void;
  placeholder?: string;
  itemType?: 'string' | 'number';
  className?: string;
  fixedLength: number;
}

export const ArrayInput: React.FC<ArrayInputProps> = ({
  value = [],
  onChange,
  placeholder = 'Enter item',
  itemType = 'string',
  className = '',
  fixedLength,
}) => {
  const [items, setItems] = useState<string[]>([]);

  // Sync with external value and ensure fixed length
  useEffect(() => {
    let itemsToSet = value.map(String);

    // Ensure the array has the correct length
    while (itemsToSet.length < fixedLength) {
      itemsToSet.push('');
    }
    if (itemsToSet.length > fixedLength) {
      itemsToSet = itemsToSet.slice(0, fixedLength);
    }

    setItems(itemsToSet);
  }, [value, fixedLength]);

  const handleItemChange = (index: number, itemValue: string) => {
    const newItems = [...items];
    newItems[index] = itemValue;
    setItems(newItems);

    // Convert to proper type and update parent
    const convertedItems = newItems.map(item => {
      if (itemType === 'number') {
        const num = parseFloat(item);
        return isNaN(num) ? 0 : num;
      }
      return item;
    });
    onChange(convertedItems);
  };

  return (
    <div className={`space-y-2 ${className}`}>
      {items.map((item, index) => (
        <div key={index} className="flex items-center space-x-2">
          <Input
            type={itemType === 'string' ? 'text' : 'number'}
            value={item}
            onChange={(newValue) => handleItemChange(index, newValue)}
            placeholder={`${placeholder} ${index + 1}`}
            className="flex-1"
          />
        </div>
      ))}
    </div>
  );
};
