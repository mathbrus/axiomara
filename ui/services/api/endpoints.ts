import axios from 'axios';
import { OHLCVData, OHLCVAvailability, Experiment, Trial } from '@/types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL;

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const fetchAvailableOHLCV = () => {
  return api.get<OHLCVAvailability>('/api/available/ohlcv/');
};

export const fetchOHLCVData = (params: {
  exchange: string;
  pair: string;
  start: string;
  end: string;
}) => {
  return api.get<OHLCVData[]>('/api/ohlcv/', { params });
};

export const fetchAvailableExperiments = () => {
  return api.get<Experiment[]>('/api/available/experiments/');
};

export const fetchAvailableTrials = (experimentId: string) => {
  return api.get<Trial[]>(`/api/available/trials/${experimentId}`);
}; 