import { ExperimentsModel, TrialsModel } from '@/types/api-types';
import { ExpandableProps } from './base-props';

export interface ExperimentCardProps extends ExpandableProps {
  experiment: ExperimentsModel;
  trials?: TrialsModel[];
  trialsLoading?: boolean;
}
