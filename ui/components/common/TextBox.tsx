import React from 'react';

interface TextBoxProps {
  title?: string;
  children: React.ReactNode;
  className?: string;
}

const TextBox = ({ title, children, className = '' }: TextBoxProps) => {
  return (
    <div className={`bg-white rounded-lg border border-gray-200 p-6 ${className}`}>
      {title && (
        <h2 className="text-xl font-semibold text-gray-800 mb-4">{title}</h2>
      )}
      <div className="prose prose-gray max-w-none">
        {children}
      </div>
    </div>
  );
};

export default TextBox; 