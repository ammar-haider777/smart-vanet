import sys
import os

# Add root directory to python path
sys.path.append(r"c:\Users\WAZIR AMMAR HAIDER\Desktop\8Th Semester\WSN\Project")

from backend.simulator import VANETSimulator
from backend.ai_routing import DQNAgent, HybridDQNAStarRouter

def test_simulation():
    print("Initializing Simulator...")
    sim = VANETSimulator(grid_size=6, spacing=200.0)
    agent = DQNAgent()
    router = HybridDQNAStarRouter(agent, sim)
    
    start = 0
    dest = 35
    
    print("Computing traditional route...")
    trad_route = sim.compute_dijkstra_path(start, dest, avoid_accidents=False)
    print("Traditional Route:", trad_route)
    
    print("Computing hybrid route...")
    hybrid_route = router.compute_hybrid_path(start, dest)
    print("Hybrid Route:", hybrid_route)
    
    # Let's test the movement step-by-step
    print("\nAdding Ambulance on Traditional Route...")
    amb = sim.add_vehicle("ambulance_0", start, dest, is_emergency=True)
    if not amb:
        print("Error adding ambulance!")
        return
        
    amb.route = trad_route
    amb.route_index = 0
    
    dt = 0.5
    steps = 0
    while sim.ambulance_active and steps < 200:
        steps += 1
        sim.step(dt)
        if "ambulance_0" in sim.vehicles:
            v = sim.vehicles["ambulance_0"]
            pos = sim.get_vehicle_coordinates(v)
            print(f"Step {steps:03d} | SimTime: {sim.sim_time:.1f}s | Edge: {v.current_edge.id if v.current_edge else 'None'} | Pos: ({pos[0]:.2f}, {pos[1]:.2f}) | RouteIdx: {v.route_index} / {len(v.route)}")
        else:
            print(f"Step {steps:03d} | Ambulance not in active vehicles list!")
            if "ambulance_0" in sim.completed_vehicles:
                print("Ambulance completed! Total Travel Time:", sim.completed_vehicles["ambulance_0"].travel_time)
            break

if __name__ == "__main__":
    test_simulation()
