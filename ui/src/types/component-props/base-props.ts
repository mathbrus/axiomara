export interface LoadingStateProps {
  loading: boolean;
  error?: string;
}

export interface LoadingDisplayProps {
  // Display configuration only (for the Loading component itself)
  size?: 'small' | 'medium' | 'large';
  text?: string;
}

export interface ExpandableProps {
  isExpanded: boolean;
  onToggleExpansion: () => void;
}
