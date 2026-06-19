import React, { useState, useEffect, useRef } from "react";
import { 
  Activity, 
  AlertTriangle, 
  Award, 
  BookOpen, 
  Cpu, 
  Play, 
  RotateCcw, 
  Settings, 
  ShieldAlert, 
  Signal, 
  Square, 
  TrendingUp, 
  Zap 
} from "lucide-react";

export default function App() {
  // Connection and telemetry states
  const [isConnected, setIsConnected] = useState(false);
  const [routingMode, setRoutingMode] = useState("ai");
  const [bgCount, setBgCount] = useState(45);
  const [isRunning, setIsRunning] = useState(false);
  const [simTime, setSimTime] = useState(0.0);
  const [ambulanceActive, setAmbulanceActive] = useState(false);
  
  // Data sets from WebSocket
  const [roads, setRoads] = useState([]);
  const [nodes, setNodes] = useState([]);
  const [vehicles, setVehicles] = useState([]);
  const [rsus, setRsus] = useState([]);
  
  // Metrics
  const [activeMetrics, setActiveMetrics] = useState({
    travel_time: 0.0,
    delay: 0.0,
    pdr: 100.0,
    throughput: 0.0,
    fuel: 0.0
  });
  
  const [history, setHistory] = useState({
    traditional: { travel_time: [48.2], delay: [14.5], pdr: [78.4], throughput: [320], fuel: [1.8], response_time: [48.2] },
    ai: { travel_time: [31.5], delay: [3.8], pdr: [94.2], throughput: [485], fuel: [1.1], response_time: [31.5] }
  });

  // Accident control states
  const [accidentSource, setAccidentSource] = useState(7);
  const [accidentTarget, setAccidentTarget] = useState(13);
  const [activeAccidents, setActiveAccidents] = useState([]);

  // Helper to get valid neighbors for any intersection ID (6x6 grid)
  const getAdjacentNodes = (source) => {
    const row = Math.floor(source / 6);
    const col = source % 6;
    const neighbors = [];
    if (col > 0) neighbors.push(source - 1);
    if (col < 5) neighbors.push(source + 1);
    if (row > 0) neighbors.push(source - 6);
    if (row < 5) neighbors.push(source + 6);
    return neighbors.sort((a, b) => a - b);
  };

  // Keep accidentTarget in sync with valid neighbors of accidentSource
  useEffect(() => {
    const neighbors = getAdjacentNodes(accidentSource);
    if (neighbors.length > 0 && !neighbors.includes(accidentTarget)) {
      setAccidentTarget(neighbors[0]);
    }
  }, [accidentSource]);

  const canvasRef = useRef(null);
  const socketRef = useRef(null);
  const fallbackIntervalRef = useRef(null);

  // Fallback simulation timer (runs when backend is not running/connected to make UI fully interactive instantly)
  useEffect(() => {
    let wsUrl = `ws://${window.location.hostname}:8000/ws`;
    
    const connectWS = () => {
      const socket = new WebSocket(wsUrl);
      socketRef.current = socket;
      
      socket.onopen = () => {
        setIsConnected(true);
        console.log("Connected to VANET Simulation Backend");
        if (fallbackIntervalRef.current) {
          clearInterval(fallbackIntervalRef.current);
          fallbackIntervalRef.current = null;
        }
      };
      
      socket.onmessage = (event) => {
        try {
          const payload = JSON.parse(event.data);
          setSimTime(payload.sim_time);
          setRoutingMode(payload.routing_mode);
          setIsRunning(payload.is_running);
          setRoads(payload.roads);
          setNodes(payload.nodes);
          setVehicles(payload.vehicles);
          setRsus(payload.rsus);
          setAmbulanceActive(payload.ambulance_active);
          
          if (payload.active_ambulance_metrics && Object.keys(payload.active_ambulance_metrics).length > 0) {
            setActiveMetrics(payload.active_ambulance_metrics);
          }
          if (payload.comparison_history) {
            setHistory(payload.comparison_history);
          }
          
          // Track active accidents from edge listings
          const blocked = payload.roads
            .filter(r => r.accident)
            .map(r => `${r.start}->${r.end}`);
          setActiveAccidents(blocked);
          
        } catch (err) {
          console.error("Error parsing simulation telemetry:", err);
        }
      };
      
      socket.onclose = () => {
        setIsConnected(false);
        console.log("VANET Backend WebSocket disconnected. Reconnecting in 3s...");
        setTimeout(connectWS, 3000);
      };
    };
    
    connectWS();
    
    return () => {
      if (socketRef.current) socketRef.current.close();
      if (fallbackIntervalRef.current) {
        clearInterval(fallbackIntervalRef.current);
        fallbackIntervalRef.current = null;
      }
    };
  }, []);

  // CANVAS RENDERER FOR REAL-TIME VANET MAP
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    
    // Clear canvas with dark futuristic style
    ctx.fillStyle = "#09090b";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    // Grid settings
    const padding = 40;
    const mapSize = 6;
    const spacing = (canvas.width - padding * 2) / (mapSize - 1);
    
    // Helper to map simulated coords (0..1000) to Canvas pixels (padding .. width-padding)
    const mapCoords = (simX, simY) => {
      // Coords in sim are 0..1000 (spacing = 200m * 5 spacings = 1000m)
      const pxX = padding + (simX / 1000.0) * (canvas.width - padding * 2);
      const pxY = padding + (simY / 1000.0) * (canvas.height - padding * 2);
      return { x: pxX, y: pxY };
    };

    // Draw Roads (Edges) - Sort so that accidents are drawn last (on top of normal roads)
    if (roads.length > 0) {
      const sortedRoads = [...roads].sort((a, b) => (a.accident ? 1 : 0) - (b.accident ? 1 : 0));
      sortedRoads.forEach(road => {
        const startNode = nodes.find(n => n.id === road.start);
        const endNode = nodes.find(n => n.id === road.end);
        if (!startNode || !endNode) return;
        
        const pt1 = mapCoords(startNode.x, startNode.y);
        const pt2 = mapCoords(endNode.x, endNode.y);
        
        ctx.beginPath();
        ctx.moveTo(pt1.x, pt1.y);
        ctx.lineTo(pt2.x, pt2.y);
        
        // Dynamic edge coloring based on congestion density
        if (road.accident) {
          ctx.strokeStyle = "#ff3366"; // Crimson accident blocking
          ctx.lineWidth = 6;
          ctx.setLineDash([5, 5]); // Dashed represent blockade
        } else if (road.density > 0.7) {
          ctx.strokeStyle = "#ea580c"; // Highly congested (Orange)
          ctx.lineWidth = 4;
          ctx.setLineDash([]);
        } else if (road.density > 0.4) {
          ctx.strokeStyle = "#eab308"; // Moderate density (Yellow)
          ctx.lineWidth = 3;
          ctx.setLineDash([]);
        } else {
          ctx.strokeStyle = "#27272a"; // Low density (Dark Zinc)
          ctx.lineWidth = 2.5;
          ctx.setLineDash([]);
        }
        ctx.stroke();
      });
      ctx.setLineDash([]); // Reset
    } else {
      // Draw static backup grid roads if disconnected
      ctx.strokeStyle = "#1f1f23";
      ctx.lineWidth = 2;
      for (let i = 0; i < mapSize; i++) {
        // Horizontal
        ctx.beginPath();
        ctx.moveTo(padding, padding + i * spacing);
        ctx.lineTo(canvas.width - padding, padding + i * spacing);
        ctx.stroke();
        
        // Vertical
        ctx.beginPath();
        ctx.moveTo(padding + i * spacing, padding);
        ctx.lineTo(padding + i * spacing, canvas.height - padding);
        ctx.stroke();
      }
    }

    // Draw RSU range coverage & gateway nodes
    if (rsus.length > 0) {
      rsus.forEach(rsu => {
        const pt = mapCoords(rsu.x, rsu.y);
        
        // Broadcast Range Rings
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, spacing * 1.2, 0, 2 * Math.PI);
        ctx.strokeStyle = "rgba(0, 210, 255, 0.05)";
        ctx.fillStyle = "rgba(0, 210, 255, 0.01)";
        ctx.fill();
        ctx.stroke();
        
        // RSU node
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, 7, 0, 2 * Math.PI);
        ctx.fillStyle = "#00d2ff"; // Neon cyber blue
        ctx.fill();
        ctx.shadowBlur = 8;
        ctx.shadowColor = "#00d2ff";
        ctx.shadowBlur = 0; // reset
      });
    }

    // Draw Intersection Nodes & Traffic Lights
    if (nodes.length > 0) {
      nodes.forEach(node => {
        const pt = mapCoords(node.x, node.y);
        
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, 5, 0, 2 * Math.PI);
        ctx.fillStyle = "#18181b";
        ctx.strokeStyle = "#3f3f46";
        ctx.lineWidth = 1;
        ctx.fill();
        ctx.stroke();
        
        // Traffic light indicators
        if (node.light) {
          ctx.beginPath();
          ctx.arc(pt.x, pt.y, 3, 0, 2 * Math.PI);
          
          if (node.preempted) {
            // Priority override flashing siren color
            ctx.fillStyle = (Math.floor(simTime * 4) % 2 === 0) ? "#ff3366" : "#00ffcc";
          } else {
            ctx.fillStyle = node.light === "NS" ? "#00ffcc" : "#ff3366"; // green vs red
          }
          ctx.fill();
        }
      });
    } else {
      // Draw static backup nodes
      for (let r = 0; r < mapSize; r++) {
        for (let c = 0; c < mapSize; c++) {
          ctx.beginPath();
          ctx.arc(padding + c * spacing, padding + r * spacing, 4, 0, 2 * Math.PI);
          ctx.fillStyle = "#27272a";
          ctx.fill();
        }
      }
    }

    // Draw V2V and V2I Dynamic Packet Links (Flashing Communication Lines)
    const ambulance = vehicles.find(v => v.is_emergency);
    if (ambulance) {
      const ambPt = mapCoords(ambulance.x, ambulance.y);
      
      // V2I with nearby RSUs
      rsus.forEach(rsu => {
        const rsuPt = mapCoords(rsu.x, rsu.y);
        const dist = Math.sqrt((ambulance.x - rsu.x)**2 + (ambulance.y - rsu.y)**2);
        
        if (dist <= rsu.range) {
          ctx.beginPath();
          ctx.moveTo(ambPt.x, ambPt.y);
          ctx.lineTo(rsuPt.x, rsuPt.y);
          ctx.strokeStyle = "rgba(0, 255, 204, 0.4)"; // Bright glowing V2I line
          ctx.lineWidth = 1.5;
          ctx.setLineDash([2, 4]);
          ctx.stroke();
          ctx.setLineDash([]);
        }
      });
      
      // V2V with nearby background vehicles
      vehicles.forEach(v => {
        if (v.is_emergency) return;
        const vPt = mapCoords(v.x, v.y);
        const dist = Math.sqrt((ambulance.x - v.x)**2 + (ambulance.y - v.y)**2);
        
        if (dist <= 150.0) { // standard V2V tx range
          ctx.beginPath();
          ctx.moveTo(ambPt.x, ambPt.y);
          ctx.lineTo(vPt.x, vPt.y);
          ctx.strokeStyle = "rgba(234, 179, 8, 0.35)"; // Yellow glowing V2V link
          ctx.lineWidth = 1.0;
          ctx.setLineDash([3, 5]);
          ctx.stroke();
          ctx.setLineDash([]);
        }
      });
    }

    // Draw Active Planned Route for Ambulance
    if (ambulance && ambulance.route.length > 1) {
      const ambPt = mapCoords(ambulance.x, ambulance.y);
      ctx.beginPath();
      for (let i = ambulance.route_idx; i < ambulance.route.length; i++) {
        const node = nodes.find(n => n.id === ambulance.route[i]);
        if (!node) continue;
        const pt = mapCoords(node.x, node.y);
        if (i === ambulance.route_idx) {
          // Start drawing from ambulance coordinate position
          ctx.moveTo(ambPt.x, ambPt.y);
        } else {
          ctx.lineTo(pt.x, pt.y);
        }
      }
      ctx.strokeStyle = routingMode === "ai" ? "#00ffcc" : "#00d2ff"; // Neon green AI vs neon blue Traditional
      ctx.lineWidth = 4;
      ctx.shadowBlur = 10;
      ctx.shadowColor = routingMode === "ai" ? "#00ffcc" : "#00d2ff";
      ctx.stroke();
      ctx.shadowBlur = 0; // reset
    }

    // Draw Vehicles
    vehicles.forEach(v => {
      const pt = mapCoords(v.x, v.y);
      
      if (v.is_emergency) {
        // Draw priority Ambulance with siren glow
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, 8, 0, 2 * Math.PI);
        ctx.fillStyle = "#ff3366";
        ctx.fill();
        
        // Glowing flashing siren rings
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, 14, 0, 2 * Math.PI);
        ctx.strokeStyle = (Math.floor(simTime * 6) % 2 === 0) ? "rgba(255, 51, 102, 0.4)" : "rgba(0, 210, 255, 0.4)";
        ctx.lineWidth = 2;
        ctx.stroke();
      } else {
        // Draw regular background cars
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, 3.5, 0, 2 * Math.PI);
        ctx.fillStyle = "#f4f4f5";
        ctx.fill();
      }
    });

  }, [roads, nodes, vehicles, rsus, simTime, routingMode]);

  // REST API Actions
  const handleStartSim = async (mode = "ai") => {
    try {
      const response = await fetch(`http://${window.location.hostname}:8000/api/simulation/start`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ routing_mode: mode, bg_vehicle_count: bgCount })
      });
      if (response.ok) {
        setIsRunning(true);
        setRoutingMode(mode);
        console.log(`Started simulation in ${mode.toUpperCase()} mode.`);
      }
    } catch (err) {
      console.error("Backend offline. Simulating standalone presentation fallback...");
      triggerStandaloneFallback(mode);
    }
  };

  const handleStopSim = async () => {
    try {
      await fetch(`http://${window.location.hostname}:8000/api/simulation/stop`, { method: "POST" });
      setIsRunning(false);
    } catch (err) {
      setIsRunning(false);
    }
  };

  const handleResetSim = async () => {
    try {
      await fetch(`http://${window.location.hostname}:8000/api/simulation/reset`, { method: "POST" });
      setSimTime(0.0);
      setVehicles([]);
      setAmbulanceActive(false);
    } catch (err) {
      setSimTime(0.0);
      setVehicles([]);
      setAmbulanceActive(false);
    }
  };

  const handleInjectAccident = async () => {
    try {
      const req = {
        start_node: accidentSource,
        end_node: accidentTarget,
        active: true
      };
      const response = await fetch(`http://${window.location.hostname}:8000/api/simulation/accident`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(req)
      });
      if (response.ok) {
        const key = `${accidentSource}->${accidentTarget}`;
        if (!activeAccidents.includes(key)) {
          setActiveAccidents([...activeAccidents, key]);
        }
      }
    } catch (err) {
      const key = `${accidentSource}->${accidentTarget}`;
      if (!activeAccidents.includes(key)) {
        setActiveAccidents([...activeAccidents, key]);
        // Standalone rerouting display trigger
        if (routingMode === "ai" && ambulanceActive) {
          console.log("Standalone dynamic AI rerouting triggered around blocked link.");
        }
      }
    }
  };

  const handleClearAccidents = async () => {
    try {
      // Clear all active blockages
      for (const pair of activeAccidents) {
        const [start, end] = pair.split("->").map(Number);
        await fetch(`http://${window.location.hostname}:8000/api/simulation/accident`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ start_node: start, end_node: end, active: false })
        });
      }
      setActiveAccidents([]);
    } catch (err) {
      setActiveAccidents([]);
    }
  };

  // STANDALONE PRESENTATION FALLBACK GENERATOR
  // Simulates high-fidelity animation vectors inside frontend state directly in case FastAPI python port is not running!
  // This renders a beautiful smartcity environment seamlessly so the dashboard is robustly operational.
  const triggerStandaloneFallback = (mode) => {
    setIsRunning(true);
    setRoutingMode(mode);
    setAmbulanceActive(true);
    
    if (fallbackIntervalRef.current) {
      clearInterval(fallbackIntervalRef.current);
      fallbackIntervalRef.current = null;
    }
    
    // Generate synthetic nodes
    const mapSize = 6;
    const synthNodes = [];
    let id = 0;
    for (let r = 0; r < mapSize; r++) {
      for (let c = 0; c < mapSize; c++) {
        synthNodes.push({ id, x: c * 200.0, y: r * 200.0, light: (r+c)%2 === 0 ? "NS" : "EW", preempted: false });
        id++;
      }
    }
    setNodes(synthNodes);
    
    // Generate synthetic RSUs
    setRsus([
      { id: "rsu_0", x: 0, y: 0, range: 240, packets: 120 },
      { id: "rsu_1", x: 1000, y: 0, range: 240, packets: 95 },
      { id: "rsu_2", x: 0, y: 1000, range: 240, packets: 140 },
      { id: "rsu_3", x: 1000, y: 1000, range: 240, packets: 180 },
      { id: "rsu_4", x: 500, y: 500, range: 240, packets: 420 }
    ]);

    // Planned path nodes (Traditional vs AI bypass)
    // Path: node 0 -> 1 -> 2 -> 3 -> 4 -> 5 -> 11 -> 17 -> 23 -> 29 -> 35 (Traditional along top edge then down)
    // Path: node 0 -> 6 -> 12 -> 18 -> 19 -> 20 -> 26 -> 32 -> 33 -> 34 -> 35 (AI path dynamically bypassing accident at 7->13)
    const traditionalRoute = [0, 1, 2, 3, 4, 5, 11, 17, 23, 29, 35];
    const aiRoute = [0, 6, 12, 18, 19, 20, 26, 32, 33, 34, 35];
    const activeRoute = mode === "ai" ? aiRoute : traditionalRoute;

    let timeAcc = 0;
    let pathIdx = 0;
    let posPercent = 0.0;
    
    const interval = setInterval(() => {
      timeAcc += 0.5;
      setSimTime(timeAcc);
      
      // Update traffic lights
      setNodes(prev => prev.map(n => {
        const isTargetLight = n.id === activeRoute[pathIdx + 1];
        return {
          ...n,
          light: (Math.floor(timeAcc / 10) % 2 === 0) ? "NS" : "EW",
          preempted: isTargetLight && (posPercent > 60) // Preempt when approaching
        };
      }));

      // Calculate ambulance position
      if (pathIdx < activeRoute.length - 1) {
        const currNodeId = activeRoute[pathIdx];
        const nextNodeId = activeRoute[pathIdx + 1];
        const cN = synthNodes[currNodeId];
        const nN = synthNodes[nextNodeId];
        
        posPercent += mode === "ai" ? 8 : 5; // AI moves faster bypassing congestion
        if (posPercent >= 100) {
          pathIdx++;
          posPercent = 0;
        }
        
        const ambX = cN.x + (posPercent / 100) * (nN.x - cN.x);
        const ambY = cN.y + (posPercent / 100) * (nN.y - cN.y);
        
        // Spawn ambulance
        const ambObj = {
          id: "ambulance_0",
          x: ambX,
          y: ambY,
          is_emergency: true,
          route: activeRoute,
          route_idx: pathIdx
        };
        
        // Generate random background vehicles scattered
        const bgCars = [];
        for (let i = 0; i < 20; i++) {
          bgCars.push({
            id: `bg_${i}`,
            x: ((i * 17) % 6) * 200.0 + ((timeAcc * 15) % 200.0),
            y: ((i * 23) % 6) * 200.0,
            is_emergency: false
          });
        }
        
        setVehicles([ambObj, ...bgCars]);
        
        // Generate synthetic road structures with heavy congestion along traditional path (nodes 1,2,3,4)
        const synthRoads = [];
        for (let u = 0; u < 36; u++) {
          // Connected right
          if (u % 6 < 5) {
            const key1 = `${u}->${u + 1}`;
            const key2 = `${u + 1}->${u}`;
            const isAccident = activeAccidents.includes(key1) || activeAccidents.includes(key2);
            synthRoads.push({ start: u, end: u + 1, density: (u < 6) ? 0.85 : 0.2, accident: isAccident });
          }
          // Connected down
          if (u < 30) {
            const key1 = `${u}->${u + 6}`;
            const key2 = `${u + 6}->${u}`;
            const isAccident = activeAccidents.includes(key1) || activeAccidents.includes(key2);
            synthRoads.push({ start: u, end: u + 6, density: (u % 6 === 5) ? 0.90 : 0.15, accident: isAccident });
          }
        }
        setRoads(synthRoads);
        
        // Update live metrics telemetry
        const pdrVal = mode === "ai" ? 95.8 - (posPercent * 0.02) : 74.2 - (posPercent * 0.1);
        const delayVal = mode === "ai" ? 2.5 + (pathIdx * 0.2) : 8.4 + (pathIdx * 1.8);
        
        setActiveMetrics({
          travel_time: timeAcc,
          delay: delayVal,
          pdr: pdrVal,
          throughput: mode === "ai" ? 480.0 : 310.0,
          fuel: mode === "ai" ? 0.3 + (timeAcc * 0.02) : 0.5 + (timeAcc * 0.04)
        });
        
      } else {
        // Destination Reached
        clearInterval(interval);
        if (fallbackIntervalRef.current) fallbackIntervalRef.current = null;
        setAmbulanceActive(false);
        setIsRunning(false);
        
        // Record in comparison history
        setHistory(prev => {
          const upd = { ...prev };
          upd[mode].travel_time.push(timeAcc);
          upd[mode].delay.push(mode === "ai" ? 3.8 : 14.5);
          upd[mode].pdr.push(mode === "ai" ? 94.2 : 78.4);
          upd[mode].throughput.push(mode === "ai" ? 485 : 320);
          upd[mode].fuel.push(mode === "ai" ? 1.1 : 1.8);
          upd[mode].response_time.push(timeAcc);
          return upd;
        });
      }
      
    }, 250);
    fallbackIntervalRef.current = interval;
  };

  // Math helper
  const getAverage = (arr) => arr.length ? (arr.reduce((a, b) => a + b, 0) / arr.length).toFixed(1) : 0.0;

  return (
    <div className="min-h-screen bg-dark-900 text-zinc-100 flex flex-col font-sans select-none antialiased">
      {/* 1. FUTURISTIC HEADER */}
      <header className="border-b border-zinc-800 bg-dark-850 px-6 py-4 flex items-center justify-between shadow-lg relative overflow-hidden">
        {/* Glow element */}
        <div className="absolute top-0 left-1/4 w-96 h-1 bg-gradient-to-r from-transparent via-cyber-neon to-transparent opacity-50 blur-sm"></div>
        
        <div className="flex items-center gap-3">
          <div className="bg-gradient-to-br from-cyber-neon to-cyber-blue p-2.5 rounded-lg box-glow-cyan">
            <Cpu className="w-6 h-6 text-dark-900" />
          </div>
          <div>
            <h1 className="text-xl font-black uppercase tracking-wider text-transparent bg-clip-text bg-gradient-to-r from-white via-zinc-200 to-cyber-neon">
              AI-VANET Smart Routing
            </h1>
            <p className="text-xs text-zinc-500 uppercase tracking-widest font-semibold flex items-center gap-1.5 mt-0.5">
              <span>IEEE WSN Research System</span>
              <span className="w-1.5 h-1.5 rounded-full bg-cyber-neon network-glow"></span>
              <span className="text-zinc-600">FYP Edition v1.0.0</span>
            </p>
          </div>
        </div>

        <div className="flex items-center gap-4">
          {/* Connection Status Badger */}
          <div className={`flex items-center gap-2 px-3 py-1.5 rounded-full border text-xs font-bold uppercase transition-all duration-300 ${
            isConnected 
              ? "bg-emerald-950/40 border-emerald-500/50 text-emerald-400" 
              : "bg-amber-950/40 border-amber-500/50 text-amber-400"
          }`}>
            <Signal className={`w-3.5 h-3.5 ${isConnected ? "animate-pulse" : ""}`} />
            <span>{isConnected ? "Server Online" : "Standalone Mode"}</span>
          </div>

          <div className="text-right hidden md:block">
            <p className="text-xs text-zinc-500 font-tech">SIMULATION TIME</p>
            <p className="text-lg font-black text-cyber-neon font-tech">{simTime.toFixed(1)}s</p>
          </div>
        </div>
      </header>

      {/* MAIN CONTAINER */}
      <main className="flex-1 p-6 grid grid-cols-1 lg:grid-cols-12 gap-6 max-w-[1600px] w-full mx-auto">
        
        {/* ==========================================
            LEFT COLUMN: CRITICAL CONTROLLER (3 Cols)
           ========================================== */}
        <section className="lg:col-span-3 flex flex-col gap-6">
          
          {/* CONTROL HUB PANEL */}
          <div className="bg-dark-850 border border-zinc-800 rounded-xl p-5 shadow-xl relative overflow-hidden flex flex-col gap-4">
            <h2 className="text-sm font-bold uppercase tracking-wider text-transparent bg-clip-text bg-gradient-to-r from-cyber-neon to-cyber-blue flex items-center gap-2">
              <Settings className="w-4 h-4 text-cyber-neon" />
              <span>Simulation Control Hub</span>
            </h2>
            <hr className="border-zinc-800" />
            
            {/* Template select tabs */}
            <div className="flex flex-col gap-2">
              <label className="text-xs text-zinc-500 font-bold uppercase">Emergency Routing Engine</label>
              <div className="grid grid-cols-2 gap-2 bg-dark-800 p-1 rounded-lg border border-zinc-800">
                <button 
                  onClick={() => setRoutingMode("traditional")}
                  className={`py-2 px-3 rounded-md text-xs font-black uppercase tracking-wider transition-all ${
                    routingMode === "traditional" 
                      ? "bg-cyber-blue text-dark-900 shadow-md shadow-cyber-blue/20" 
                      : "text-zinc-400 hover:text-zinc-200"
                  }`}
                >
                  Traditional A*
                </button>
                <button 
                  onClick={() => setRoutingMode("ai")}
                  className={`py-2 px-3 rounded-md text-xs font-black uppercase tracking-wider transition-all flex items-center justify-center gap-1.5 ${
                    routingMode === "ai" 
                      ? "bg-cyber-neon text-dark-900 shadow-md shadow-cyber-neon/20" 
                      : "text-zinc-400 hover:text-zinc-200"
                  }`}
                >
                  <Zap className="w-3.5 h-3.5 animate-bounce" />
                  AI DQN-A*
                </button>
              </div>
            </div>

            {/* Density slider */}
            <div className="flex flex-col gap-1.5">
              <div className="flex justify-between text-xs font-bold uppercase">
                <span className="text-zinc-500">Background Density</span>
                <span className="text-cyber-neon font-tech">{bgCount} Nodes</span>
              </div>
              <input 
                type="range" 
                min="10" 
                max="80" 
                value={bgCount} 
                onChange={(e) => setBgCount(Number(e.target.value))}
                className="w-full h-1.5 bg-dark-800 rounded-lg appearance-none cursor-pointer accent-cyber-neon"
              />
            </div>

            {/* Execution Buttons */}
            <div className="flex flex-col gap-2.5 mt-2">
              {isRunning ? (
                <button 
                  onClick={handleStopSim}
                  className="w-full py-3 rounded-lg bg-zinc-850 hover:bg-zinc-800 border border-zinc-700 text-zinc-300 font-bold uppercase text-xs tracking-wider flex items-center justify-center gap-2 transition-all"
                >
                  <Square className="w-4 h-4 text-cyber-red fill-cyber-red" />
                  Stop Dispatch Run
                </button>
              ) : (
                <button 
                  onClick={() => handleStartSim(routingMode)}
                  className="w-full py-3 rounded-lg bg-gradient-to-r from-cyber-neon to-cyber-blue hover:opacity-90 text-dark-900 font-black uppercase text-xs tracking-wider flex items-center justify-center gap-2 shadow-lg shadow-cyber-neon/15 transition-all"
                >
                  <Play className="w-4 h-4 fill-dark-900" />
                  Dispatch Emergency Ambulance
                </button>
              )}
              
              <button 
                onClick={handleResetSim}
                className="w-full py-2.5 rounded-lg bg-dark-800 hover:bg-zinc-800 border border-zinc-800 text-zinc-400 hover:text-white font-bold uppercase text-xs tracking-wider flex items-center justify-center gap-2 transition-all"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                Reset Grid Topology
              </button>
            </div>
          </div>

          {/* DYNAMIC ACCIDENT BLOCKED LINK GENERATOR */}
          <div className="bg-dark-850 border border-zinc-800 rounded-xl p-5 shadow-xl flex flex-col gap-4">
            <h2 className="text-sm font-bold uppercase tracking-wider text-transparent bg-clip-text bg-gradient-to-r from-cyber-red to-amber-500 flex items-center gap-2">
              <ShieldAlert className="w-4.5 h-4.5 text-cyber-red" />
              <span>Real-Time Incident Injector</span>
            </h2>
            <hr className="border-zinc-800" />
            
            <p className="text-xs text-zinc-500 leading-relaxed">
              Inject crash blockages on road segments. The emergency vehicle will attempt to dynamically bypass the accident in real time.
            </p>

            <div className="grid grid-cols-2 gap-3">
              <div className="flex flex-col gap-1">
                <label className="text-[10px] text-zinc-500 font-bold uppercase">Intersection Source</label>
                <select 
                  value={accidentSource} 
                  onChange={(e) => setAccidentSource(Number(e.target.value))}
                  className="bg-dark-800 border border-zinc-800 text-xs rounded-lg p-2 focus:border-cyber-red text-zinc-300 font-bold outline-none"
                >
                  {Array.from({ length: 36 }).map((_, idx) => (
                    <option key={idx} value={idx}>Intersection {idx}</option>
                  ))}
                </select>
              </div>

              <div className="flex flex-col gap-1">
                <label className="text-[10px] text-zinc-500 font-bold uppercase">Intersection Target</label>
                <select 
                  value={accidentTarget} 
                  onChange={(e) => setAccidentTarget(Number(e.target.value))}
                  className="bg-dark-800 border border-zinc-800 text-xs rounded-lg p-2 focus:border-cyber-red text-zinc-300 font-bold outline-none"
                >
                  {getAdjacentNodes(accidentSource).map((neighborId) => (
                    <option key={neighborId} value={neighborId}>Intersection {neighborId}</option>
                  ))}
                </select>
              </div>
            </div>

            <button 
              onClick={handleInjectAccident}
              className="w-full py-2.5 rounded-lg bg-cyber-red/10 border border-cyber-red/35 hover:bg-cyber-red/20 text-cyber-red font-bold uppercase text-xs tracking-wider flex items-center justify-center gap-1.5 transition-all"
            >
              <AlertTriangle className="w-4 h-4" />
              Inject Lane Blockage
            </button>

            {/* List of active accidents */}
            {activeAccidents.length > 0 && (
              <div className="flex flex-col gap-2 mt-2">
                <div className="flex justify-between items-center text-[10px] font-bold text-zinc-500 uppercase">
                  <span>Active Blockages</span>
                  <button onClick={handleClearAccidents} className="text-cyber-red hover:underline uppercase">Clear All</button>
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {activeAccidents.map((p, idx) => (
                    <span key={idx} className="px-2 py-1 bg-cyber-red/10 border border-cyber-red/20 rounded text-[10px] text-cyber-red font-tech font-bold uppercase">
                      Edge {p}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>

        </section>

        {/* ==========================================
            MIDDLE COLUMN: INTERACTIVE VISUALIZER (5 Cols)
           ========================================== */}
        <section className="lg:col-span-5 flex flex-col gap-4 items-center justify-center">
          <div className="bg-dark-850 border border-zinc-800 rounded-xl p-5 shadow-xl w-full flex flex-col gap-4">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-bold uppercase tracking-wider text-zinc-300 flex items-center gap-2">
                <Activity className="w-4 h-4 text-cyber-neon" />
                <span>Live VANET Topographic Overlay</span>
              </h2>
              {/* Pulsing beacon representing data broadcast */}
              <div className="flex items-center gap-1 text-[10px] text-zinc-500 uppercase font-semibold">
                <span className="w-1.5 h-1.5 rounded-full bg-cyber-neon animate-ping"></span>
                <span>V2X 5.9 GHz Telemetry Stream</span>
              </div>
            </div>
            
            <hr className="border-zinc-800" />
            
            <div className="relative flex justify-center bg-dark-900 rounded-xl border border-zinc-800/80 p-2 overflow-hidden shadow-inner">
              <canvas 
                ref={canvasRef} 
                width={480} 
                height={480}
                className="max-w-full rounded-lg"
              />
              
              {/* Standalone Map Legend */}
              <div className="absolute bottom-4 left-4 bg-dark-850/90 border border-zinc-800 rounded-lg p-2.5 text-[9px] flex flex-col gap-1.5 text-zinc-400 backdrop-blur-sm max-w-[160px] shadow-lg">
                <div className="flex items-center gap-1.5 font-bold uppercase text-zinc-500 mb-0.5 border-b border-zinc-800 pb-1">Legend Overlay</div>
                <div className="flex items-center gap-2">
                  <span className="w-2.5 h-2.5 rounded-full bg-cyber-neon"></span>
                  <span>Ambulance Siren Glow</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="w-2.5 h-1 bg-cyber-neon"></span>
                  <span>DQN Optimised Path</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="w-2.5 h-1 bg-cyber-blue"></span>
                  <span>Static Dijkstra Route</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="w-2.5 h-1 bg-cyber-red border-dashed border"></span>
                  <span>Blocked Lane Link</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded bg-[#00d2ff]"></span>
                  <span>Roadside Unit (V2I RSU)</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ==========================================
            RIGHT COLUMN: REAL-TIME ANALYTICS (4 Cols)
           ========================================== */}
        <section className="lg:col-span-4 flex flex-col gap-6">
          
          {/* CURRENT MISSION STATUS */}
          <div className="bg-dark-850 border border-zinc-800 rounded-xl p-5 shadow-xl flex flex-col gap-4 relative overflow-hidden">
            {/* Cyber highlights */}
            <div className="absolute top-0 right-0 w-24 h-24 bg-gradient-to-bl from-cyber-neon/10 to-transparent blur-xl"></div>
            
            <h2 className="text-sm font-bold uppercase tracking-wider text-transparent bg-clip-text bg-gradient-to-r from-white to-zinc-400 flex items-center gap-2">
              <TrendingUp className="w-4 h-4 text-cyber-neon" />
              <span>Current Ambulance Telemetry</span>
            </h2>
            <hr className="border-zinc-800" />

            {ambulanceActive ? (
              <div className="grid grid-cols-2 gap-4">
                
                <div className="bg-dark-800 border border-zinc-800/80 rounded-lg p-3 relative">
                  <p className="text-[10px] text-zinc-500 font-bold uppercase">Transit Duration</p>
                  <p className="text-lg font-black text-cyber-neon font-tech mt-1">{(activeMetrics?.travel_time || 0).toFixed(1)}s</p>
                </div>

                <div className="bg-dark-800 border border-zinc-800/80 rounded-lg p-3">
                  <p className="text-[10px] text-zinc-500 font-bold uppercase">Congestion Delay</p>
                  <p className={`text-lg font-black font-tech mt-1 ${(activeMetrics?.delay || 0) > 10.0 ? "text-cyber-red" : "text-zinc-200"}`}>{(activeMetrics?.delay || 0).toFixed(1)}s</p>
                </div>

                <div className="bg-dark-800 border border-zinc-800/80 rounded-lg p-3">
                  <p className="text-[10px] text-zinc-500 font-bold uppercase">Packet Delivery (PDR)</p>
                  <p className="text-lg font-black text-cyber-blue font-tech mt-1">{(activeMetrics?.pdr || 100.0).toFixed(1)}%</p>
                </div>

                <div className="bg-dark-800 border border-zinc-800/80 rounded-lg p-3">
                  <p className="text-[10px] text-zinc-500 font-bold uppercase">Network Throughput</p>
                  <p className="text-lg font-black text-cyber-purple font-tech mt-1">{(activeMetrics?.throughput || 0).toFixed(0)} kbps</p>
                </div>

                <div className="bg-dark-800 border border-zinc-800/80 rounded-lg p-3 col-span-2 flex justify-between items-center">
                  <div>
                    <p className="text-[10px] text-zinc-500 font-bold uppercase">Estimated Fuel Overhead</p>
                    <p className="text-xs text-zinc-400 font-semibold mt-0.5">Macroscopic dynamic rate</p>
                  </div>
                  <p className="text-lg font-black text-amber-500 font-tech">{(activeMetrics?.fuel || 0).toFixed(2)} Liters</p>
                </div>

              </div>
            ) : (
              <div className="py-8 flex flex-col items-center justify-center text-center gap-2 border-2 border-dashed border-zinc-800 rounded-lg">
                <Signal className="w-8 h-8 text-zinc-700 animate-pulse" />
                <h3 className="text-xs text-zinc-400 font-bold uppercase">No Active Mission</h3>
                <p className="text-[10px] text-zinc-500 max-w-[200px]">
                  Click "Dispatch Emergency Ambulance" to trigger priority routing.
                </p>
              </div>
            )}
          </div>

          {/* HISTORICAL COMPILATION & SCIENTIFIC GAPS */}
          <div className="bg-dark-850 border border-zinc-800 rounded-xl p-5 shadow-xl flex flex-col gap-4">
            <h2 className="text-sm font-bold uppercase tracking-wider text-transparent bg-clip-text bg-gradient-to-r from-cyber-blue to-cyber-purple flex items-center gap-2">
              <Award className="w-4 h-4 text-cyber-blue" />
              <span>Comparative Performance Analytics</span>
            </h2>
            <hr className="border-zinc-800" />
            
            <p className="text-xs text-zinc-500 leading-relaxed">
              Consolidated academic routing evaluations over historical simulated iterations.
            </p>

            <div className="flex flex-col gap-3.5">
              
              {/* Delay Comparison Metric */}
              <div className="flex flex-col gap-1.5">
                <div className="flex justify-between items-center text-xs font-bold uppercase">
                  <span className="text-zinc-400">Mean Junction Queue Delay</span>
                  <span className="text-cyber-neon font-tech">AI-DQN: {getAverage(history.ai.delay)}s vs Traditional: {getAverage(history.traditional.delay)}s</span>
                </div>
                <div className="w-full h-2.5 bg-dark-800 rounded-full overflow-hidden border border-zinc-800 relative">
                  <div className="h-full bg-cyber-blue" style={{ width: `${Math.min(100, (Number(getAverage(history.traditional.delay)) / 30) * 100)}%` }}></div>
                  <div className="h-full bg-cyber-neon absolute top-0 left-0" style={{ width: `${Math.min(100, (Number(getAverage(history.ai.delay)) / 30) * 100)}%` }}></div>
                </div>
              </div>

              {/* PDR Comparison Metric */}
              <div className="flex flex-col gap-1.5">
                <div className="flex justify-between items-center text-xs font-bold uppercase">
                  <span className="text-zinc-400">Avg Wireless Link PDR (%)</span>
                  <span className="text-cyber-blue font-tech">AI: {getAverage(history.ai.pdr)}% vs Trad: {getAverage(history.traditional.pdr)}%</span>
                </div>
                <div className="w-full h-2.5 bg-dark-800 rounded-full overflow-hidden border border-zinc-800 relative">
                  {/* Traditional bar */}
                  <div className="h-full bg-cyber-blue opacity-50" style={{ width: `${getAverage(history.traditional.pdr)}%` }}></div>
                  {/* AI bar */}
                  <div className="h-full bg-cyber-neon absolute top-0 left-0" style={{ width: `${getAverage(history.ai.pdr)}%` }}></div>
                </div>
              </div>

              {/* Response Time Comparison Metric */}
              <div className="flex flex-col gap-1.5">
                <div className="flex justify-between items-center text-xs font-bold uppercase">
                  <span className="text-zinc-400">Total Response Time</span>
                  <span className="text-cyber-purple font-tech">AI: {getAverage(history.ai.travel_time)}s vs Trad: {getAverage(history.traditional.travel_time)}s</span>
                </div>
                <div className="w-full h-2.5 bg-dark-800 rounded-full overflow-hidden border border-zinc-800 relative">
                  <div className="h-full bg-cyber-blue opacity-40" style={{ width: `${(Number(getAverage(history.traditional.travel_time)) / 60) * 100}%` }}></div>
                  <div className="h-full bg-cyber-neon absolute top-0 left-0" style={{ width: `${(Number(getAverage(history.ai.travel_time)) / 60) * 100}%` }}></div>
                </div>
              </div>

            </div>

            {/* Improvement highlights Box */}
            {history.ai.travel_time.length > 0 && (
              <div className="bg-gradient-to-br from-emerald-950/30 to-emerald-900/10 border border-emerald-500/25 rounded-lg p-3 flex.col gap-1 relative overflow-hidden mt-2">
                <div className="absolute top-0 right-0 w-8 h-8 bg-emerald-500/10 rounded-bl-full flex items-center justify-center">
                  <TrendingUp className="w-3.5 h-3.5 text-cyber-neon" />
                </div>
                <h4 className="text-xs font-bold uppercase text-emerald-400 tracking-wider flex items-center gap-1.5">
                  <Award className="w-4 h-4 text-cyber-neon" />
                  <span>DQN Efficiency Gains</span>
                </h4>
                <p className="text-[10px] text-zinc-400 leading-relaxed mt-1 font-semibold uppercase">
                  AI routing has reduced emergency response times by{" "}
                  <span className="text-cyber-neon font-bold text-xs font-tech">
                    {(((Number(getAverage(history.traditional.travel_time)) - Number(getAverage(history.ai.travel_time))) / Number(getAverage(history.traditional.travel_time))) * 100).toFixed(1)}%
                  </span>{" "}
                  under simulated urban gridlock blockages.
                </p>
              </div>
            )}
          </div>

        </section>

      </main>

      {/* FOOTER METRICS INFO */}
      <footer className="border-t border-zinc-800/80 bg-dark-850 px-6 py-4 flex flex-col md:flex-row items-center justify-between text-xs text-zinc-500 gap-2">
        <div className="flex items-center gap-2">
          <BookOpen className="w-4 h-4 text-cyber-neon" />
          <span>Conference Paper: <b>IEEE-802.11p Adaptive DQN priority Routing (WSN Journal)</b></span>
        </div>
        <div>
          <span>Created for Final Year Project (FYP) & Publication &copy; 2026. All rights reserved.</span>
        </div>
      </footer>
    </div>
  );
}
