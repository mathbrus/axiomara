import axios from 'axios';

const API_BASE = 'http://localhost:8000';

interface OHLCVParams {
  exchange: string;
  pair: string;
  start: number;
  end: number;
}

interface PerformanceParams {
  strategy_name: string;
  experiment_id: string;
  trial_id: string;
}

export const fetchOHLCV = async ({ exchange, pair, start, end }: OHLCVParams) => {
  return axios.get(`${API_BASE}/ohlcv/`, {
    params: {
      exchange,
      pair,
      start,
      end
    }
  });
};

export const fetchPerformance = async ({ strategy_name, experiment_id, trial_id }: PerformanceParams) => {
  return axios.get(`${API_BASE}/performance/`, {
    params: {
      strategy_name,
      experiment_id,
      trial_id
    }
  });
};

// Helper functions to get available data
export const fetchAvailableOHLCV = async () => {
  return axios.get(`${API_BASE}/available/ohlcv/`);
};

export const fetchAvailablePerformance = async () => {
  return axios.get(`${API_BASE}/available/performance/`);
}; 