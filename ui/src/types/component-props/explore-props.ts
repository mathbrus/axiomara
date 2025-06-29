import { OHLCVModel } from '@/types/api-types';
import { LoadingStateProps } from './base-props';

export interface DataDisplayProps extends LoadingStateProps {
  data: OHLCVModel[] | undefined;
}

export interface OHLCVFormProps {
  selectedExchange: string;
  selectedPair: string;
  startTime: string;
  endTime: string;
  availableExchanges: string[];
  availablePairs: string[];
  availabilityLoading: boolean;
  dataLoading: boolean;
  onExchangeChange: (exchange: string) => void;
  onPairChange: (pair: string) => void;
  onStartTimeChange: (time: string) => void;
  onEndTimeChange: (time: string) => void;
  onFetchData: () => void;
  onReset: () => void;
}
