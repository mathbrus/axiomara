interface ErrorMessageProps {
  message: string;
}

export const ErrorMessage = ({ message }: ErrorMessageProps) => (
  <div className="p-4 bg-red-50 border border-red-200 rounded text-red-600">
    {message}
  </div>
); 