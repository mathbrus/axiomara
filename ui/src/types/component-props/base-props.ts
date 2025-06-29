export interface LoadingStateProps {
  loading: boolean;
  error?: string;
}

export interface ExpandableProps {
  isExpanded: boolean;
  onToggleExpansion: () => void;
}
