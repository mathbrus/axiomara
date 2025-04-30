import { useEffect, useState } from 'react';
import { CandleChart } from '../components/CandleChart';
import { PerformanceChart } from '../components/PerformanceChart';
import { 
  fetchAvailableOHLCV, 
  fetchAvailablePerformance, 
  fetchOHLCV, 
  fetchPerformance 
} from '../utils/api';

type ViewType = 'ohlcv' | 'performance';

interface OHLCVAvailability {
  exchanges: string[];
  pairs_by_exchange: Record<string, string[]>;
}

interface PerformanceAvailability {
  strategies: string[];
  experiments_by_strategy: Record<string, string[]>;
  trials_by_experiment: Record<string, string[]>;
}

const Home = () => {
  // View type state
  const [viewType, setViewType] = useState<ViewType>('ohlcv');
  
  // Available data state
  const [availableOHLCV, setAvailableOHLCV] = useState<OHLCVAvailability | null>(null);
  const [availablePerformance, setAvailablePerformance] = useState<PerformanceAvailability | null>(null);
  
  // Selection states for OHLCV
  const [selectedExchange, setSelectedExchange] = useState<string>('');
  const [selectedPair, setSelectedPair] = useState<string>('');
  const [startTimestamp, setStartTimestamp] = useState<string>('');
  const [endTimestamp, setEndTimestamp] = useState<string>('');
  
  // Selection states for Performance
  const [selectedStrategy, setSelectedStrategy] = useState<string>('');
  const [selectedExperiment, setSelectedExperiment] = useState<string>('');
  const [selectedTrial, setSelectedTrial] = useState<string>('');
  
  // Chart data state
  const [chartData, setChartData] = useState<any>(null);
  
  // Fetch available data on mount
  useEffect(() => {
    const fetchAvailableData = async () => {
      try {
        const [ohlcvData, perfData] = await Promise.all([
          fetchAvailableOHLCV(),
          fetchAvailablePerformance()
        ]);
        console.log('API Response - Available OHLCV:', ohlcvData);
        console.log('API Response - Available Performance:', perfData);
        setAvailableOHLCV(ohlcvData.data);
        setAvailablePerformance(perfData.data);
      } catch (error) {
        console.error('Error fetching available data:', error);
      }
    };
    
    fetchAvailableData();
  }, []);
  
  // Fetch OHLCV data when selections change
  useEffect(() => {
    const fetchOHLCVData = async () => {
      if (!selectedExchange || !selectedPair || !startTimestamp || !endTimestamp) return;
      
      try {
        const response = await fetchOHLCV({
          exchange: selectedExchange,
          pair: selectedPair,
          start: parseInt(startTimestamp),
          end: parseInt(endTimestamp)
        });
        console.log('API Response - OHLCV Data:', response);
        setChartData(response.data);
      } catch (error) {
        console.error('Error fetching OHLCV data:', error);
        setChartData(null);
      }
    };
    
    if (viewType === 'ohlcv') {
      fetchOHLCVData();
    }
  }, [viewType, selectedExchange, selectedPair, startTimestamp, endTimestamp]);
  
  // Fetch Performance data when selections change
  useEffect(() => {
    const fetchPerformanceData = async () => {
      if (!selectedStrategy || !selectedExperiment || !selectedTrial) return;
      
      try {
        const response = await fetchPerformance({
          strategy_name: selectedStrategy,
          experiment_id: selectedExperiment,
          trial_id: selectedTrial
        });
        console.log('API Response - Performance Data:', response);
        setChartData(response.data);
      } catch (error) {
        console.error('Error fetching Performance data:', error);
        setChartData(null);
      }
    };
    
    if (viewType === 'performance') {
      fetchPerformanceData();
    }
  }, [viewType, selectedStrategy, selectedExperiment, selectedTrial]);

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-6">Trading Dashboard</h1>
      
      {/* View Type Selector */}
      <div className="mb-6">
        <select 
          value={viewType}
          onChange={(e) => setViewType(e.target.value as ViewType)}
          className="p-2 border rounded"
        >
          <option value="ohlcv">OHLCV Data</option>
          <option value="performance">Performance Data</option>
        </select>
      </div>
      
      {/* OHLCV Controls */}
      {viewType === 'ohlcv' && availableOHLCV && (
        <div className="space-y-4 mb-6">
          <select
            value={selectedExchange}
            onChange={(e) => {
              setSelectedExchange(e.target.value);
              setSelectedPair('');
            }}
            className="p-2 border rounded block w-full"
          >
            <option value="">Select Exchange</option>
            {availableOHLCV.exchanges.map(exchange => (
              <option key={exchange} value={exchange}>{exchange}</option>
            ))}
          </select>
          
          {selectedExchange && (
            <select
              value={selectedPair}
              onChange={(e) => setSelectedPair(e.target.value)}
              className="p-2 border rounded block w-full"
            >
              <option value="">Select Pair</option>
              {availableOHLCV.pairs_by_exchange[selectedExchange]?.map(pair => (
                <option key={pair} value={pair}>{pair}</option>
              ))}
            </select>
          )}

          {/* Timestamp inputs */}
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Start Timestamp
              </label>
              <input
                type="number"
                value={startTimestamp}
                onChange={(e) => setStartTimestamp(e.target.value)}
                placeholder="Unix timestamp"
                className="p-2 border rounded block w-full"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                End Timestamp
              </label>
              <input
                type="number"
                value={endTimestamp}
                onChange={(e) => setEndTimestamp(e.target.value)}
                placeholder="Unix timestamp"
                className="p-2 border rounded block w-full"
              />
            </div>
          </div>
        </div>
      )}
      
      {/* Performance Controls */}
      {viewType === 'performance' && availablePerformance && (
        <div className="space-y-4 mb-6">
          <select
            value={selectedStrategy}
            onChange={(e) => {
              setSelectedStrategy(e.target.value);
              setSelectedExperiment('');
              setSelectedTrial('');
            }}
            className="p-2 border rounded block w-full"
          >
            <option value="">Select Strategy</option>
            {availablePerformance.strategies.map(strategy => (
              <option key={strategy} value={strategy}>{strategy}</option>
            ))}
          </select>
          
          {selectedStrategy && (
            <select
              value={selectedExperiment}
              onChange={(e) => {
                setSelectedExperiment(e.target.value);
                setSelectedTrial('');
              }}
              className="p-2 border rounded block w-full"
            >
              <option value="">Select Experiment</option>
              {availablePerformance.experiments_by_strategy[selectedStrategy]?.map(exp => (
                <option key={exp} value={exp}>{exp}</option>
              ))}
            </select>
          )}
          
          {selectedExperiment && (
            <select
              value={selectedTrial}
              onChange={(e) => setSelectedTrial(e.target.value)}
              className="p-2 border rounded block w-full"
            >
              <option value="">Select Trial</option>
              {availablePerformance.trials_by_experiment[`${selectedStrategy}.${selectedExperiment}`]?.map(trial => (
                <option key={trial} value={trial}>{trial}</option>
              ))}
            </select>
          )}
        </div>
      )}
      
      {/* Chart Display */}
      <div className="mt-6">
        {!chartData && <p>Select options to view data</p>}
        
        {chartData && viewType === 'ohlcv' && (
          <CandleChart data={chartData} />
        )}
        
        {chartData && viewType === 'performance' && (
          <PerformanceChart data={chartData} />
        )}
      </div>
    </div>
  );
};

export default Home; 