export interface Strategy {
  id: string;
  name: string;
  description: string;
  module: string;
  className: string;
  parameters: Record<string, number[]>;
  category: string;
  complexity: string;
  risk_level: string;
}
