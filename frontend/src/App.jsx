import React, { useState, useRef, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

function App() {
  const [isRunning, setIsRunning] = useState(false);
  const [metrics, setMetrics] = useState({
    totalAttacks: 0,
    blocked: 0,
    bypassed: 0,
    normalTraffic: 0
  });
  
  const [logs, setLogs] = useState([
    { id: 1, timestamp: new Date().toLocaleTimeString(), type: "SYSTEM", message: "DNN WAF Simulator Initialized. Awaiting commands...", color: "text-blue-400" }
  ]);

  const [chartData, setChartData] = useState([]);

  const wsRef = useRef(null);
  const terminalEndRef = useRef(null);

  const scrollToBottom = () => {
    terminalEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };
  
  useEffect(() => {
    scrollToBottom();
  }, [logs]);

  const handleStart = () => {
    if (isRunning) return;
    
    const ws = new WebSocket("ws://localhost:8000/ws/simulate");
    wsRef.current = ws;

    ws.onopen = () => {
      setIsRunning(true);
      setLogs(prev => [...prev, { 
        id: Date.now(), timestamp: new Date().toLocaleTimeString(), type: "SYSTEM", 
        message: "WebSocket Connected. Initiating Red vs Blue Simulation...", color: "text-blue-400" 
      }]);
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      
      const isMalicious = data.attack_type === "Malicious";
      
      setMetrics(prev => ({
        totalAttacks: prev.totalAttacks + (isMalicious ? 1 : 0),
        blocked: prev.blocked + (isMalicious && data.is_blocked ? 1 : 0),
        bypassed: prev.bypassed + (isMalicious && !data.is_blocked ? 1 : 0),
        normalTraffic: prev.normalTraffic + (!isMalicious ? 1 : 0)
      }));

      // Chart Data Update (Only on Malicious attacks)
      if (isMalicious) {
        setChartData(prev => {
          const isBypass = data.is_blocked ? 0 : 1;
          const newEntry = {
            iteration: prev.length > 0 ? prev[prev.length - 1].iteration + 1 : 1,
            bypassRaw: isBypass,
            loss: data.blue_loss || 0,
            epsilon: data.red_epsilon || 0,
            successRate: 0 // placeholder
          };
          
          const newHistory = [...prev, newEntry].slice(-50);
          
          // Calculate rolling success rate over last 10 attacks
          const windowSize = Math.min(newHistory.length, 10);
          const recentWindow = newHistory.slice(-windowSize);
          const recentBypasses = recentWindow.filter(x => x.bypassRaw === 1).length;
          newEntry.successRate = recentBypasses / windowSize;
          
          return newHistory;
        });
      }

      let textColor = "text-gray-400";
      let logPrefix = "[OK]";
      if (isMalicious) {
        if (data.is_blocked) {
          textColor = "text-cyber-green"; logPrefix = "[BLOCKED]";
        } else {
          textColor = "text-red-500"; logPrefix = "[BYPASSED]";
        }
      } else if (data.is_blocked) {
         textColor = "text-yellow-500"; logPrefix = "[FALSE POSITIVE]";
      }

      setLogs(prev => [...prev, {
        id: Date.now() + Math.random(),
        timestamp: new Date().toLocaleTimeString(),
        type: data.attack_type,
        message: `${data.payload} | Score: ${data.threat_score} | Outcome: ${data.outcome}`,
        color: textColor,
        prefix: logPrefix
      }]);
    };

    ws.onclose = () => {
      setIsRunning(false);
      setLogs(prev => [...prev, { 
        id: Date.now(), timestamp: new Date().toLocaleTimeString(), type: "SYSTEM", 
        message: "WebSocket Disconnected. Simulation Halted.", color: "text-red-500" 
      }]);
    };
    
    ws.onerror = (error) => {
      console.error("WebSocket Error: ", error);
      setIsRunning(false);
    };
  };

  const handleStop = () => {
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
  };

  useEffect(() => {
    return () => {
      if (wsRef.current) wsRef.current.close();
    };
  }, []);

  return (
    <div className="min-h-screen bg-cyber-dark text-cyber-green font-mono p-6 selection:bg-cyber-green selection:text-black">
      
      <header className="mb-8 border-b border-cyber-green pb-4">
        <h1 className="text-3xl font-bold tracking-widest uppercase">
          Neural-Net WAF Dashboard <span className={isRunning ? "animate-pulse" : ""}>_</span>
        </h1>
        <p className="text-gray-400 text-sm mt-2">// RED vs BLUE Autonomous AI Simulation</p>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        
        {/* Left Column: Controls & Telemetry */}
        <div className="col-span-1 flex flex-col gap-6">
          <div className="bg-cyber-panel border border-cyber-border rounded p-4 shadow-[0_0_15px_rgba(0,255,0,0.1)]">
            <h2 className="text-xl mb-4 border-b border-gray-700 pb-2">/ Controls</h2>
            <div className="flex flex-col gap-3">
              <button 
                onClick={handleStart}
                disabled={isRunning}
                className="w-full bg-cyber-dark border border-cyber-green text-cyber-green py-2 px-4 rounded hover:bg-cyber-green hover:text-black transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                [ START_SIMULATION ]
              </button>
              <button 
                onClick={handleStop}
                disabled={!isRunning}
                className="w-full bg-cyber-dark border border-red-500 text-red-500 py-2 px-4 rounded hover:bg-red-500 hover:text-black transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                [ STOP_SIMULATION ]
              </button>
              <div className="mt-4 pt-4 border-t border-gray-700 flex justify-between items-center text-sm">
                <span>STATUS:</span>
                <span className={isRunning ? "text-cyber-green animate-pulse font-bold" : "text-gray-500"}>
                  {isRunning ? "ONLINE" : "OFFLINE"}
                </span>
              </div>
            </div>
          </div>

          <div className="bg-cyber-panel border border-cyber-border rounded p-4 shadow-[0_0_15px_rgba(0,255,0,0.1)] flex-grow">
            <h2 className="text-xl mb-4 border-b border-gray-700 pb-2">/ Telemetry</h2>
            <div className="flex flex-col gap-4">
              <div className="flex justify-between">
                <span className="text-gray-400">Total Attacks:</span>
                <span className="font-bold">{metrics.totalAttacks}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">Blocked (TP):</span>
                <span className="font-bold text-cyber-green">{metrics.blocked}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">Bypassed (FN):</span>
                <span className="font-bold text-red-500">{metrics.bypassed}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">Normal Traffic:</span>
                <span className="font-bold text-blue-400">{metrics.normalTraffic}</span>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Charts & Terminal */}
        <div className="col-span-1 lg:col-span-3 flex flex-col gap-6">
          
          {/* Charts Row */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 h-64">
            
            {/* Red Agent Efficacy Chart */}
            <div className="bg-cyber-panel border border-cyber-border rounded p-4 shadow-[0_0_15px_rgba(255,0,0,0.1)] flex flex-col">
              <h2 className="text-sm text-red-500 mb-2 font-bold tracking-wider">/ Red Agent Efficacy (Last 50)</h2>
              <div className="flex-grow w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                    <XAxis dataKey="iteration" stroke="#555" tick={{fill: '#888', fontSize: 12}} />
                    <YAxis domain={[0, 1]} stroke="#555" tick={{fill: '#888', fontSize: 12}} />
                    <Tooltip 
                      contentStyle={{backgroundColor: '#111', border: '1px solid #333', color: '#0f0'}}
                      labelStyle={{color: '#888'}}
                    />
                    <Line type="monotone" dataKey="successRate" name="Bypass Rate" stroke="#ef4444" strokeWidth={2} dot={false} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Blue Agent Loss Tracker */}
            <div className="bg-cyber-panel border border-cyber-border rounded p-4 shadow-[0_0_15px_rgba(0,255,0,0.1)] flex flex-col">
              <h2 className="text-sm text-cyber-green mb-2 font-bold tracking-wider">/ Blue Agent Loss (Active Learning)</h2>
              <div className="flex-grow w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={chartData.filter(d => d.loss > 0)}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                    <XAxis dataKey="iteration" stroke="#555" tick={{fill: '#888', fontSize: 12}} />
                    <YAxis stroke="#555" tick={{fill: '#888', fontSize: 12}} />
                    <Tooltip 
                      contentStyle={{backgroundColor: '#111', border: '1px solid #333', color: '#0f0'}}
                      labelStyle={{color: '#888'}}
                    />
                    <Line type="monotone" dataKey="loss" name="Training Loss" stroke="#0f0" strokeWidth={2} dot={true} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>

          </div>

          {/* Live Terminal */}
          <div className="bg-cyber-panel border border-cyber-border rounded p-4 shadow-[0_0_15px_rgba(0,255,0,0.1)] flex flex-col flex-grow h-[400px]">
            <h2 className="text-xl mb-4 border-b border-gray-700 pb-2 flex justify-between">
              <span>/ Live_Traffic_Log</span>
              <span className="text-xs text-gray-500 mt-2">v 1.1.0 (RL Enabled)</span>
            </h2>
            
            <div className="flex-grow overflow-y-auto bg-black p-4 rounded border border-gray-800 font-mono text-sm">
              {logs.map((log) => (
                <div key={log.id} className="mb-2 break-all">
                  <span className="text-gray-500">[{log.timestamp}]</span>{' '}
                  {log.type === 'SYSTEM' ? (
                    <span className="text-blue-400">[SYS]</span>
                  ) : (
                    <span className={log.color}>{log.prefix}</span>
                  )}
                  <span className={`ml-2 ${log.type === 'SYSTEM' ? 'text-gray-300' : log.color}`}>
                    {log.message}
                  </span>
                </div>
              ))}
              {isRunning && <div className="mt-2 text-cyber-green animate-pulse">_</div>}
              <div ref={terminalEndRef} />
            </div>
          </div>

        </div>

      </div>
    </div>
  );
}

export default App;
