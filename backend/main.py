import asyncio
import json
import logging
import random
from typing import Dict, List, Set
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.simulator import VANETSimulator, Vehicle
from backend.ai_routing import DQNAgent, HybridDQNAStarRouter
from backend.predictor import TrafficPredictor

# Setup logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("VANETBackend")

app = FastAPI(title="AI VANET Smart Routing Backend")

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# SIMULATION GLOBAL COORDINATOR STATE
# ==========================================
class SimCoordinator:
    def __init__(self):
        self.sim = VANETSimulator(grid_size=6, spacing=200.0)
        self.agent = DQNAgent()
        self.predictor = TrafficPredictor()
        self.router = HybridDQNAStarRouter(self.agent, self.sim)
        
        self.routing_mode = "ai"  # "traditional" or "ai"
        self.bg_vehicle_count = 40
        self.sim_speed = 1.0  # speed factor
        self.is_running = False
        
        # Historical metrics for charting
        self.metrics_history = {
            "traditional": {
                "travel_time": [],
                "delay": [],
                "pdr": [],
                "throughput": [],
                "fuel": [],
                "response_time": []
            },
            "ai": {
                "travel_time": [],
                "delay": [],
                "pdr": [],
                "throughput": [],
                "fuel": [],
                "response_time": []
            }
        }
        
        self.active_ambulance_metrics = {}
        self.current_run_type = "ai"

    def reset_simulation(self):
        """Resets simulation state, preserving metrics history"""
        self.sim = VANETSimulator(grid_size=6, spacing=200.0)
        self.router = HybridDQNAStarRouter(self.agent, self.sim)
        self.active_ambulance_metrics = {}
        
        # Spawn initial background vehicles
        self.spawn_background_traffic()
        logger.info("Simulation state reset.")

    def spawn_background_traffic(self):
        """Spawns standard background vehicles to create traffic flow"""
        for i in range(self.bg_vehicle_count):
            start = random.randint(0, self.sim.grid_size ** 2 - 1)
            dest = random.randint(0, self.sim.grid_size ** 2 - 1)
            while start == dest:
                dest = random.randint(0, self.sim.grid_size ** 2 - 1)
            self.sim.add_vehicle(f"bg_car_{i}", start, dest, is_emergency=False)

    def trigger_ambulance(self, routing_mode: str = "ai") -> bool:
        """Spawns the priority emergency ambulance with the selected routing system"""
        self.reset_simulation()
        self.routing_mode = routing_mode
        self.current_run_type = routing_mode
        
        # Spawn ambulance at Top-Left (node 0) to Bottom-Right (node 35 in 6x6)
        start = 0
        dest = self.sim.grid_size ** 2 - 1
        
        amb = self.sim.add_vehicle("ambulance_0", start, dest, is_emergency=True)
        if not amb:
            return False
            
        # Select route
        if routing_mode == "ai":
            # Proactive Hybrid DQN-A* Path
            path = self.router.compute_hybrid_path(start, dest, predictor_ref=self.predictor)
            amb.route = path
        else:
            # Traditional Shortest Path A* (doesn't account for dynamic density/accidents)
            path = self.sim.compute_dijkstra_path(start, dest, avoid_accidents=False)
            amb.route = path
            
        amb.route_index = 0
        
        # Set active ambulance tracking metrics
        self.active_ambulance_metrics = {
            "mode": routing_mode,
            "path": path,
            "travel_time": 0.0,
            "delay": 0.0,
            "pdr": 1.0,
            "throughput": 0.0,
            "fuel": 0.0,
            "completed": False
        }
        
        logger.info(f"Ambulance spawned with {routing_mode.upper()} path: {path}")
        return True

    def toggle_accident(self, start: int, end: int, active: bool):
        """Spawns an accident on a specific road segment to trigger rerouting"""
        self.sim.set_accident(start, end, active)
        logger.info(f"Accident state set to {active} on edge_{start}_to_{end}")
        
        # Proactively trigger ambulance rerouting if AI mode is enabled
        if self.routing_mode == "ai" and self.sim.ambulance_active:
            amb = self.sim.vehicles.get("ambulance_0")
            if amb and amb.current_edge:
                curr_node = amb.current_edge.end_node
                dest = amb.destination
                # Recalculate path from the next node
                new_path = self.router.compute_hybrid_path(curr_node, dest, predictor_ref=self.predictor)
                if new_path:
                    # Stitch current route index (preserving the active edge target node) with the new dynamic route
                    amb.route = amb.route[:amb.route_index + 2] + new_path[1:]
                    logger.info(f"AI Rerouted Ambulance path to: {amb.route}")

    def update_metrics(self):
        """Updates active ambulance telemetry metrics or registers completed run stats"""
        if not self.sim.ambulance_active:
            # Check if ambulance was completed and we need to save the final metrics run
            if "ambulance_0" in self.sim.completed_vehicles and not self.active_ambulance_metrics.get("completed", True):
                amb = self.sim.completed_vehicles["ambulance_0"]
                mode = self.active_ambulance_metrics["mode"]
                
                # Math modeling: Packet Delivery Ratio
                pdr_val = amb.packets_received / max(1, amb.packets_sent)
                avg_throughput = amb.total_throughput / max(1.0, amb.travel_time)
                
                self.metrics_history[mode]["travel_time"].append(round(amb.travel_time, 1))
                self.metrics_history[mode]["delay"].append(round(amb.delay, 1))
                self.metrics_history[mode]["pdr"].append(round(pdr_val * 100.0, 1))
                self.metrics_history[mode]["throughput"].append(round(avg_throughput / 1e3, 1))  # to kbps
                self.metrics_history[mode]["fuel"].append(round(amb.fuel_consumed, 2))
                self.metrics_history[mode]["response_time"].append(round(amb.travel_time, 1))
                
                self.active_ambulance_metrics["completed"] = True
                logger.info(f"Finished {mode.upper()} routing run. Saved metrics.")
            return

        # Continuous tracking
        amb = self.sim.vehicles.get("ambulance_0")
        if amb:
            pdr_val = amb.packets_received / max(1, amb.packets_sent)
            avg_throughput = amb.total_throughput / max(1.0, amb.travel_time)
            
            self.active_ambulance_metrics.update({
                "travel_time": round(amb.travel_time, 1),
                "delay": round(amb.delay, 1),
                "pdr": round(pdr_val * 100.0, 1),
                "throughput": round(avg_throughput / 1e3, 1),  # kbps
                "fuel": round(amb.fuel_consumed, 2)
            })

coordinator = SimCoordinator()

# ==========================================
# WEBSOCKET MANAGER
# ==========================================
class ConnectionManager:
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in list(self.active_connections):
            try:
                await connection.send_text(message)
            except Exception:
                self.disconnect(connection)

manager = ConnectionManager()

# ==========================================
# REST API MODELS & ROUTERS
# ==========================================
class InitConfig(BaseModel):
    routing_mode: str  # "ai" or "traditional"
    bg_vehicle_count: int

class AccidentRequest(BaseModel):
    start_node: int
    end_node: int
    active: bool

@app.post("/api/simulation/start")
async def start_sim(config: InitConfig):
    coordinator.bg_vehicle_count = config.bg_vehicle_count
    coordinator.trigger_ambulance(config.routing_mode)
    coordinator.is_running = True
    # Broadcast state immediately
    payload = build_telemetry_payload()
    await manager.broadcast(json.dumps(payload))
    return {"status": "started", "routing_mode": config.routing_mode}

@app.post("/api/simulation/stop")
async def stop_sim():
    coordinator.is_running = False
    # Broadcast state immediately
    payload = build_telemetry_payload()
    await manager.broadcast(json.dumps(payload))
    return {"status": "stopped"}

@app.post("/api/simulation/reset")
async def reset_sim():
    coordinator.reset_simulation()
    # Broadcast state immediately
    payload = build_telemetry_payload()
    await manager.broadcast(json.dumps(payload))
    return {"status": "reset"}

@app.post("/api/simulation/accident")
async def set_accident(req: AccidentRequest):
    coordinator.toggle_accident(req.start_node, req.end_node, req.active)
    # Broadcast state immediately so the red dotted blockage shows up instantly on the map
    payload = build_telemetry_payload()
    await manager.broadcast(json.dumps(payload))
    return {"status": "accident_updated", "active": req.active}

@app.get("/api/metrics")
async def get_metrics():
    # Return formatted comparisons ready for the dashboard charts
    return {
        "history": coordinator.metrics_history,
        "active_ambulance": coordinator.active_ambulance_metrics
    }

# ==========================================
# WEBSOCKET STREAMING PORT
# ==========================================
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Maintain connection, handle client events if sent
            data = await websocket.receive_text()
            # Echo or process client events
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# ==========================================
# BACKGROUND SIMULATION TIMESTEP LOOP
# ==========================================
async def sim_loop():
    """Continuous simulation loop, broadcasting live 2D telemetry to frontend"""
    dt = 0.5  # simulation step size
    while True:
        if coordinator.is_running:
            # 1. Step the physical/network simulator
            coordinator.sim.step(dt)
            
            # 2. Maintain background vehicle counts (respawn when they reach destinations)
            curr_bg_count = len([v for v in coordinator.sim.vehicles.values() if not v.is_emergency])
            if curr_bg_count < coordinator.bg_vehicle_count:
                # Spawn replacements
                for i in range(coordinator.bg_vehicle_count - curr_bg_count):
                    start = random.randint(0, coordinator.sim.grid_size ** 2 - 1)
                    dest = random.randint(0, coordinator.sim.grid_size ** 2 - 1)
                    while start == dest:
                        dest = random.randint(0, coordinator.sim.grid_size ** 2 - 1)
                    coordinator.sim.add_vehicle(f"bg_car_{random.randint(100, 9999)}", start, dest, is_emergency=False)
                    
            # 3. Train predictive ML models on live traffic transitions
            for edge_id in coordinator.sim.edges:
                coordinator.predictor.collect_data_point(edge_id, coordinator.sim)
            coordinator.predictor.train_predictor()
            
            # 4. Process metrics and check run completions
            coordinator.update_metrics()
            
            # 5. Build telemetry payload to broadcast to the dashboard
            payload = build_telemetry_payload()
            await manager.broadcast(json.dumps(payload))
            
        await asyncio.sleep(dt / coordinator.sim_speed)

def build_telemetry_payload() -> dict:
    """Serializes the entire visual and logical state of the VANET for canvas rendering"""
    sim = coordinator.sim
    
    # 1. Edge/Road states (congestion & accidents)
    roads = []
    for edge_id, edge in sim.edges.items():
        roads.append({
            "id": edge.id,
            "start": edge.start_node,
            "end": edge.end_node,
            "density": edge.density,
            "accident": edge.accident,
            "speed": edge.current_speed
        })
        
    # 2. Vehicle coordinates
    vehicles_data = []
    for v in sim.vehicles.values():
        x, y = sim.get_vehicle_coordinates(v)
        vehicles_data.append({
            "id": v.id,
            "x": x,
            "y": y,
            "is_emergency": v.is_emergency,
            "speed": v.speed,
            "route": v.route,
            "route_idx": v.route_index
        })
        
    # 3. Intersection nodes & traffic light signals
    nodes_data = []
    for n in sim.nodes.values():
        nodes_data.append({
            "id": n.id,
            "x": n.x,
            "y": n.y,
            "light": n.light_state if n.has_traffic_light else None,
            "preempted": n.preempted
        })
        
    # 4. RSU gateways
    rsus_data = []
    for r in sim.rsus.values():
        rsus_data.append({
            "id": r.id,
            "x": r.x,
            "y": r.y,
            "range": r.range,
            "packets": r.packets_handled
        })
        
    return {
        "sim_time": sim.sim_time,
        "routing_mode": coordinator.routing_mode,
        "is_running": coordinator.is_running,
        "roads": roads,
        "nodes": nodes_data,
        "vehicles": vehicles_data,
        "rsus": rsus_data,
        "ambulance_active": sim.ambulance_active,
        "active_ambulance_metrics": coordinator.active_ambulance_metrics,
        "comparison_history": coordinator.metrics_history
    }

@app.on_event("startup")
async def startup_event():
    # Start simulation loop task
    asyncio.create_task(sim_loop())
    # Initialize coordinator background vehicles
    coordinator.spawn_background_traffic()
    logger.info("VANET Simulation Backend started.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)

