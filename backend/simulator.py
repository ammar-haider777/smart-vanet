import math
import random
import time
from typing import Dict, List, Tuple, Set, Optional

class Edge:
    def __init__(self, edge_id: str, start_node: int, end_node: int, length: float, lanes: int = 2, speed_limit: float = 13.89):
        """
        Represents a road segment (edge) in the network.
        - speed_limit: speed limit in m/s (default 13.89 m/s = 50 km/h)
        """
        self.id = edge_id
        self.start_node = start_node
        self.end_node = end_node
        self.length = length
        self.lanes = lanes
        self.speed_limit = speed_limit
        self.vehicles: Set[str] = set()  # Set of vehicle IDs currently on this edge
        
        # Physical capacity (scaled down so 40-80 vehicles create highly active traffic congestion)
        self.capacity = max(4, int((length / 80.0) * lanes))
        self.accident = False
        self.accident_position = 0.0  # Position of accident from start_node (in meters)
        
    @property
    def density(self) -> float:
        """Normalized density between 0.0 (empty) and 1.0 (jammed)"""
        return min(1.0, len(self.vehicles) / self.capacity)
    
    @property
    def current_speed(self) -> float:
        """
        Calculates average speed using Greenshields' macroscopic traffic flow model.
        Speed decreases linearly with density. If blocked by an accident, speed drops to minimum.
        """
        if self.accident:
            return 0.5  # Forced crawl speed past accident or complete stop
        
        # Greenshields Model: v = v_max * (1 - k/k_max)
        # Avoid complete zero speed to keep vehicles moving slowly
        speed = self.speed_limit * (1.0 - 0.95 * self.density)
        return max(0.5, speed)
    
    @property
    def travel_time(self) -> float:
        """Calculates current travel time across this edge in seconds"""
        return self.length / self.current_speed

class Node:
    def __init__(self, node_id: int, x: float, y: float, has_traffic_light: bool = True):
        """
        Represents an intersection (node) in the city grid.
        - x, y: coordinates in meters
        """
        self.id = node_id
        self.x = x
        self.y = y
        self.has_traffic_light = has_traffic_light
        
        # Traffic light states: 'NS' (North-South Green), 'EW' (East-West Green)
        self.light_state = 'NS'
        self.timer = 0.0
        self.green_duration = 30.0  # seconds
        self.yellow_duration = 3.0  # seconds
        self.preempted = False      # Priority flag for emergency vehicles
        self.preempt_held_by: Optional[str] = None
        
    def update_light(self, dt: float):
        """Updates traffic light timing cycles"""
        if self.preempted:
            # Under priority preemption, light state is locked to the preempted state
            return
        
        self.timer += dt
        if self.timer >= self.green_duration:
            # Toggle phase
            self.light_state = 'EW' if self.light_state == 'NS' else 'NS'
            self.timer = 0.0

class Vehicle:
    def __init__(self, vehicle_id: str, start_node: int, destination: int, is_emergency: bool = False):
        self.id = vehicle_id
        self.start_node = start_node
        self.destination = destination
        self.is_emergency = is_emergency
        
        # Movement attributes
        self.current_edge: Optional[Edge] = None
        self.position = 0.0  # meters from the start of the current edge
        self.route: List[int] = []  # List of node IDs representing the path
        self.route_index = 0
        
        self.speed = 0.0
        self.travel_time = 0.0
        self.fuel_consumed = 0.0  # in liters
        
        # Telemetry for metrics
        self.delay = 0.0  # Time spent below 30% of speed limit
        self.packets_sent = 0
        self.packets_received = 0
        self.packets_lost = 0
        self.total_throughput = 0.0  # cumulative bits
        self.total_latency = 0.0     # cumulative seconds for delivered packets

    def update_movement(self, dt: float, simulator_ref):
        """Updates vehicle position, speed, and handles intersection transitions"""
        if not self.current_edge:
            return
        
        self.travel_time += dt
        
        # Determine speed limit based on edge and vehicle type
        edge_speed = self.current_edge.current_speed
        if self.is_emergency:
            # Ambulances ignore speed limits slightly and drive faster than traffic flow
            self.speed = min(self.current_edge.speed_limit * 1.5, edge_speed * 1.6)
        else:
            self.speed = edge_speed
            
        # Accumulate delay metric (triggered if speed drops below 60% of free-flow limit due to traffic queues)
        speed_ratio = self.speed / (self.current_edge.speed_limit if not self.is_emergency else self.current_edge.speed_limit * 1.5)
        if speed_ratio < 0.6:
            self.delay += dt
            
        # Fuel consumption model (approximation based on speed, idling, and emergency status)
        # Higher speed or stop-and-go increases fuel consumption
        if self.speed < 1.0:
            fuel_rate = 0.0003  # Liters/sec idling
        else:
            fuel_rate = (0.0001 * (self.speed ** 1.5)) / 10.0
            
        self.fuel_consumed += fuel_rate * dt
        
        # Advance vehicle position
        self.position += self.speed * dt
        
        # Check if vehicle reached the end of the current edge
        if self.position >= self.current_edge.length:
            self.transition_to_next_edge(simulator_ref)
            
    def transition_to_next_edge(self, sim):
        """Handles intersection crossing and transitions to next road segment"""
        # Node we are currently at (intersection)
        target_node_id = self.current_edge.end_node
        node = sim.nodes[target_node_id]
        
        # Check if we have arrived at destination
        if target_node_id == self.destination:
            self.current_edge.vehicles.remove(self.id)
            self.current_edge = None
            sim.completed_vehicles[self.id] = self
            return
        
        # Find index in route
        # Since route_index is the index of the start node of current edge (route_index -> route_index + 1),
        # the next edge along the path goes from route_index + 1 to route_index + 2.
        if self.route_index + 2 < len(self.route):
            next_node_id = self.route[self.route_index + 2]
            next_edge_id = f"edge_{target_node_id}_to_{next_node_id}"
            
            if next_edge_id in sim.edges:
                next_edge = sim.edges[next_edge_id]
                
                # Check traffic light constraint if applicable
                if node.has_traffic_light and not self.is_emergency:
                    # Let's determine direction of travel
                    # Simple heuristic: NS light controls vertical movement, EW controls horizontal
                    dy = abs(sim.nodes[next_node_id].y - node.y)
                    dx = abs(sim.nodes[next_node_id].x - node.x)
                    
                    is_vertical = dy > dx
                    if (is_vertical and node.light_state != 'NS') or (not is_vertical and node.light_state != 'EW'):
                        # Light is RED, vehicle must queue at the end of the edge
                        self.position = self.current_edge.length - 1.0
                        self.speed = 0.0
                        return  # Do not cross yet
                
                # Cross intersection
                self.current_edge.vehicles.remove(self.id)
                self.current_edge = next_edge
                self.current_edge.vehicles.add(self.id)
                self.position = 0.0
                self.route_index += 1
            else:
                # Path broke, force destination reach to clean up
                self.current_edge.vehicles.remove(self.id)
                self.current_edge = None
                sim.completed_vehicles[self.id] = self
        else:
            # Route ended but not at destination, force cleanup
            self.current_edge.vehicles.remove(self.id)
            self.current_edge = None
            sim.completed_vehicles[self.id] = self

class RSU:
    def __init__(self, rsu_id: str, node_id: int, x: float, y: float, range_m: float = 200.0):
        """
        Roadside Unit (RSU) acting as the V2I infrastructure gateway.
        """
        self.id = rsu_id
        self.node_id = node_id
        self.x = x
        self.y = y
        self.range = range_m
        self.packets_handled = 0

class VANETSimulator:
    def __init__(self, grid_size: int = 6, spacing: float = 200.0):
        """
        Main simulation coordinator.
        - grid_size: NxN grid of intersections.
        - spacing: Distance in meters between adjacent intersections.
        """
        self.grid_size = grid_size
        self.spacing = spacing
        
        self.nodes: Dict[int, Node] = {}
        self.edges: Dict[str, Edge] = {}
        self.vehicles: Dict[str, Vehicle] = {}
        self.rsus: Dict[str, RSU] = {}
        
        self.completed_vehicles: Dict[str, Vehicle] = {}
        self.sim_time = 0.0
        self.ambulance_active = False
        self.ambulance_id = "ambulance_0"
        
        # Communication parameters (IEEE 802.11p)
        self.tx_range = 150.0  # meters V2V/V2I communication range
        self.base_data_rate = 6.0e6  # 6 Mbps base rate
        
        self._initialize_grid()
        self._initialize_rsus()
        
    def _initialize_grid(self):
        """Creates an NxN grid network topology"""
        node_id = 0
        for r in range(self.grid_size):
            for c in range(self.grid_size):
                x = c * self.spacing
                y = r * self.spacing
                # Intersections have traffic lights, edges are bidirectional
                self.nodes[node_id] = Node(node_id, x, y, has_traffic_light=True)
                node_id += 1
                
        # Connect grid bidirectionally
        for r in range(self.grid_size):
            for c in range(self.grid_size):
                curr_node = r * self.grid_size + c
                
                # Connect Horizontal (Right)
                if c < self.grid_size - 1:
                    next_node = curr_node + 1
                    self._add_bidirectional_edges(curr_node, next_node)
                    
                # Connect Vertical (Down)
                if r < self.grid_size - 1:
                    next_node = curr_node + self.grid_size
                    self._add_bidirectional_edges(curr_node, next_node)

    def _add_bidirectional_edges(self, u: int, v: int):
        edge1_id = f"edge_{u}_to_{v}"
        edge2_id = f"edge_{v}_to_{u}"
        self.edges[edge1_id] = Edge(edge1_id, u, v, self.spacing, lanes=2)
        self.edges[edge2_id] = Edge(edge2_id, v, u, self.spacing, lanes=2)

    def _initialize_rsus(self):
        """Places RSUs at key intersections in the grid (e.g. four corners and the center)"""
        center = self.grid_size // 2
        rsu_nodes = [
            0,                                  # Top-Left
            self.grid_size - 1,                 # Top-Right
            (self.grid_size - 1) * self.grid_size,  # Bottom-Left
            self.grid_size * self.grid_size - 1, # Bottom-Right
            center * self.grid_size + center     # Core Center
        ]
        
        for idx, node_id in enumerate(rsu_nodes):
            node = self.nodes[node_id]
            rsu_id = f"rsu_{idx}"
            self.rsus[rsu_id] = RSU(rsu_id, node_id, node.x, node.y, range_m=self.spacing * 1.2)

    def add_vehicle(self, v_id: str, start: int, dest: int, is_emergency: bool = False) -> Optional[Vehicle]:
        """Creates a vehicle and places it on its initial route edge"""
        if start == dest:
            return None
        
        vehicle = Vehicle(v_id, start, dest, is_emergency)
        path = self.compute_dijkstra_path(start, dest)
        
        if len(path) < 2:
            return None
        
        vehicle.route = path
        vehicle.route_index = 0
        
        first_edge_id = f"edge_{path[0]}_to_{path[1]}"
        if first_edge_id in self.edges:
            vehicle.current_edge = self.edges[first_edge_id]
            vehicle.current_edge.vehicles.add(vehicle.id)
            self.vehicles[v_id] = vehicle
            if is_emergency:
                self.ambulance_active = True
                self.ambulance_id = v_id
            return vehicle
        return None

    def compute_dijkstra_path(self, start: int, dest: int, avoid_accidents: bool = False) -> List[int]:
        """Computes shortest path using static static or accident-aware edge weights"""
        distances = {n: float('inf') for n in self.nodes}
        previous = {n: None for n in self.nodes}
        distances[start] = 0.0
        unvisited = set(self.nodes.keys())
        
        while unvisited:
            curr = min(unvisited, key=lambda n: distances[n])
            if curr == dest or distances[curr] == float('inf'):
                break
                
            unvisited.remove(curr)
            
            # Find neighbors
            for edge_id, edge in self.edges.items():
                if edge.start_node == curr and edge.end_node in unvisited:
                    weight = edge.length
                    if avoid_accidents and edge.accident:
                        weight += 10000.0  # Massive penalty for accident blocking
                        
                    new_dist = distances[curr] + weight
                    if new_dist < distances[edge.end_node]:
                        distances[edge.end_node] = new_dist
                        previous[edge.end_node] = curr
                        
        path = []
        curr = dest
        while curr is not None:
            path.append(curr)
            curr = previous[curr]
            
        path.reverse()
        return path if path[0] == start else []

    def set_accident(self, start_node: int, end_node: int, state: bool = True):
        """Triggers or clears a complete bidirectional road-segment blockage (accident simulation)"""
        edge_id1 = f"edge_{start_node}_to_{end_node}"
        edge_id2 = f"edge_{end_node}_to_{start_node}"
        
        if edge_id1 in self.edges:
            self.edges[edge_id1].accident = state
            if state:
                self.edges[edge_id1].accident_position = self.spacing * 0.5
                
        if edge_id2 in self.edges:
            self.edges[edge_id2].accident = state
            if state:
                self.edges[edge_id2].accident_position = self.spacing * 0.5

    def step(self, dt: float):
        """Advance simulation by dt seconds (Updates positions, lights, and V2X network)"""
        self.sim_time += dt
        
        # 1. Update Traffic Signals
        for node in self.nodes.values():
            node.update_light(dt)
            
        # 2. Update Emergency Signal Preemption
        self._process_traffic_light_preemption()
            
        # 3. Move Vehicles
        vehicles_copy = list(self.vehicles.values())
        for vehicle in vehicles_copy:
            vehicle.update_movement(dt, self)
            
        # Clean up completed vehicles
        completed_ids = [v.id for v in self.vehicles.values() if v.current_edge is None]
        for v_id in completed_ids:
            if v_id == self.ambulance_id:
                self.ambulance_active = False
            del self.vehicles[v_id]
            
        # 4. Simulate V2V/V2I Wireless Communication & Packet Metrics
        self._simulate_wireless_communication(dt)

    def _process_traffic_light_preemption(self):
        """
        Vehicular Preemption Strategy:
        If ambulance is active, locate its position. Find the next intersection on its route.
        If within preemption distance (e.g. 100m), preempt the intersection's light, locking
        it green in the direction of the ambulance's approach. Release preemption once crossed.
        """
        # Reset all preemptions first
        for node in self.nodes.values():
            node.preempted = False
            node.preempt_held_by = None
            
        if not self.ambulance_active or self.ambulance_id not in self.vehicles:
            return
            
        ambulance = self.vehicles[self.ambulance_id]
        if not ambulance.current_edge:
            return
            
        # Determine the next node the ambulance is heading towards
        target_node_id = ambulance.current_edge.end_node
        node = self.nodes[target_node_id]
        
        # Calculate distance to intersection
        dist_to_node = ambulance.current_edge.length - ambulance.position
        
        # If ambulance is within 120m, preempt traffic light
        if dist_to_node < 120.0 and node.has_traffic_light:
            node.preempted = True
            node.preempt_held_by = ambulance.id
            
            # Determine correct direction for preemption green signal
            if ambulance.route_index + 1 < len(ambulance.route):
                next_node_id = ambulance.route[ambulance.route_index + 1]
                dy = abs(self.nodes[next_node_id].y - node.y)
                dx = abs(self.nodes[next_node_id].x - node.x)
                
                is_vertical = dy > dx
                node.light_state = 'NS' if is_vertical else 'EW'

    def get_vehicle_coordinates(self, vehicle: Vehicle) -> Tuple[float, float]:
        """Calculates absolute 2D map coordinate (X, Y) of a vehicle"""
        if not vehicle.current_edge:
            node = self.nodes[vehicle.destination]
            return node.x, node.y
            
        edge = vehicle.current_edge
        n1 = self.nodes[edge.start_node]
        n2 = self.nodes[edge.end_node]
        
        fraction = vehicle.position / edge.length
        x = n1.x + fraction * (n2.x - n1.x)
        y = n1.y + fraction * (n2.y - n1.y)
        return x, y

    def _simulate_wireless_communication(self, dt: float):
        """
        Simulates dynamic packet sending between the ambulance and nearby nodes (V2V & V2I).
        Computes IEEE 802.11p mathematical path loss, delay, and packet delivery ratio (PDR).
        """
        if not self.ambulance_active or self.ambulance_id not in self.vehicles:
            return
            
        amb = self.vehicles[self.ambulance_id]
        ax, ay = self.get_vehicle_coordinates(amb)
        
        # The ambulance broadcasts telemetry packets every second (10 Hz packet rate * dt)
        packet_count = int(10 * dt)
        if packet_count == 0:
            packet_count = 1
            
        # 1. Vehicle-to-Infrastructure (V2I) communication with RSUs
        for rsu in self.rsus.values():
            dist = math.sqrt((ax - rsu.x) ** 2 + (ay - rsu.y) ** 2)
            if dist <= rsu.range:
                # Math modeling: PDR (Packet Delivery Ratio) drops with distance and channel congestion
                # Normal vehicle density within RSU coverage acts as noise/interference
                local_density = self._get_local_vehicle_density(rsu.x, rsu.y, rsu.range)
                pdr = self._calculate_pdr(dist, rsu.range, local_density)
                
                sent = packet_count
                delivered = int(sent * pdr)
                lost = sent - delivered
                
                # Update metrics
                amb.packets_sent += sent
                amb.packets_received += delivered
                amb.packets_lost += lost
                
                # Calculate latency (propagation + queue delay)
                # Propagation delay: d / speed of light (3e8 m/s)
                # Queueing delay increases exponentially as PDR drops
                propagation_delay = dist / 3.0e8
                queue_delay = 0.002 / max(0.01, pdr)  # base queue delay 2ms
                packet_delay = propagation_delay + queue_delay
                
                amb.total_latency += delivered * packet_delay
                
                # Calculate dynamic throughput (bits/sec)
                # Channel packet size = 512 bytes = 4096 bits
                channel_throughput = delivered * 4096 / dt
                amb.total_throughput += channel_throughput * dt
                
                rsu.packets_handled += delivered

        # 2. Vehicle-to-Vehicle (V2V) communication with nearby vehicles
        for other_v in self.vehicles.values():
            if other_v.id == amb.id:
                continue
                
            ox, oy = self.get_vehicle_coordinates(other_v)
            dist = math.sqrt((ax - ox) ** 2 + (ay - oy) ** 2)
            
            if dist <= self.tx_range:
                local_density = self._get_local_vehicle_density(ax, ay, self.tx_range)
                pdr = self._calculate_pdr(dist, self.tx_range, local_density)
                
                sent = packet_count
                delivered = int(sent * pdr)
                lost = sent - delivered
                
                # Update metrics
                amb.packets_sent += sent
                other_v.packets_received += delivered
                amb.packets_lost += lost
                
                # Latency & throughput
                propagation_delay = dist / 3.0e8
                queue_delay = 0.004 / max(0.01, pdr)  # slightly higher for multihop V2V
                packet_delay = propagation_delay + queue_delay
                
                amb.total_latency += delivered * packet_delay
                amb.total_throughput += (delivered * 4096)  # accum bits

    def _get_local_vehicle_density(self, x: float, y: float, radius: float) -> float:
        """Returns normalized local vehicle density within a range to model channel congestion"""
        count = 0
        for v in self.vehicles.values():
            vx, vy = self.get_vehicle_coordinates(v)
            if math.sqrt((x - vx) ** 2 + (y - vy) ** 2) <= radius:
                count += 1
        # Normalize: say, 15 vehicles in radius represents maximum load
        return min(1.0, count / 15.0)

    def _calculate_pdr(self, dist: float, tx_range: float, noise_density: float) -> float:
        """
        Mathematical modeling of Packet Delivery Ratio (PDR)
        PDR = Max(0, 1 - (d/Range)^2.5 - 0.25 * noise_density)
        """
        if dist > tx_range:
            return 0.0
        # Quadratic drop off combined with interference noise
        ratio = dist / tx_range
        pdr = 1.0 - (ratio ** 2.2) - 0.25 * noise_density
        return max(0.0, min(1.0, pdr))
