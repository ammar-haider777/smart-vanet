import os
import random
import numpy as np
from typing import List, Dict, Tuple, Optional
from backend.simulator import Edge, Node, VANETSimulator

# Try importing torch; if not present, we will provide a pure NumPy fallback to ensure 100% execution safety.
HAS_TORCH = False
try:
    import torch
    import torch.nn as nn
    import torch.optim as optim
    HAS_TORCH = True
except ImportError:
    pass

# ==========================================
# PYTORCH IMPLEMENTATION
# ==========================================
if HAS_TORCH:
    class QNetwork(nn.Module):
        def __init__(self, state_size: int, action_size: int):
            super(QNetwork, self).__init__()
            self.fc1 = nn.Linear(state_size, 64)
            self.relu1 = nn.ReLU()
            self.fc2 = nn.Linear(64, 64)
            self.relu2 = nn.ReLU()
            self.fc3 = nn.Linear(64, action_size)
            
        def forward(self, state):
            x = self.fc1(state)
            x = self.relu1(x)
            x = self.fc2(x)
            x = self.relu2(x)
            return self.fc3(x)

    class DQNAgent:
        def __init__(self, state_size: int = 8, action_size: int = 4):
            self.state_size = state_size
            self.action_size = action_size
            
            # Hyperparameters
            self.gamma = 0.95
            self.epsilon = 1.0
            self.epsilon_min = 0.05
            self.epsilon_decay = 0.995
            self.learning_rate = 0.001
            
            self.model = QNetwork(state_size, action_size)
            self.target_model = QNetwork(state_size, action_size)
            self.target_model.load_state_dict(self.model.state_dict())
            
            self.optimizer = optim.Adam(self.model.parameters(), lr=self.learning_rate)
            self.memory: List[Tuple] = []
            self.memory_max = 2000
            self.batch_size = 32

        def get_state(self, u: int, dest: int, sim: VANETSimulator) -> np.ndarray:
            """
            Extracts feature vector for a state:
            [u_x, u_y, dest_x, dest_y, dist_to_dest, avg_neighbor_density, avg_neighbor_speed, accident_nearby]
            """
            node_u = sim.nodes[u]
            node_d = sim.nodes[dest]
            
            dx = node_d.x - node_u.x
            dy = node_d.y - node_u.y
            dist = np.sqrt(dx**2 + dy**2)
            
            # Neighborhood characteristics
            densities = []
            speeds = []
            accident_nearby = 0.0
            
            # Scan outbound edges
            for edge_id, edge in sim.edges.items():
                if edge.start_node == u:
                    densities.append(edge.density)
                    speeds.append(edge.current_speed / edge.speed_limit)
                    if edge.accident:
                        accident_nearby = 1.0
                        
            avg_density = np.mean(densities) if densities else 0.0
            avg_speed = np.mean(speeds) if speeds else 1.0
            
            state = np.array([
                node_u.x / 1000.0, node_u.y / 1000.0,
                node_d.x / 1000.0, node_d.y / 1000.0,
                dist / 1000.0,
                avg_density,
                avg_speed,
                accident_nearby
            ], dtype=np.float32)
            
            return state

        def act(self, state: np.ndarray, allowed_actions: List[int]) -> int:
            """Epsilon-greedy action selection from available next nodes"""
            if not allowed_actions:
                return -1
                
            if np.random.rand() <= self.epsilon:
                return random.choice(allowed_actions)
                
            state_t = torch.FloatTensor(state).unsqueeze(0)
            with torch.no_grad():
                q_values = self.model(state_t).numpy()[0]
                
            # Filter action Q-values only for allowed nodes
            # We map node IDs in allowed_actions to action indices 0..3 based on relative coordinate quadrants
            # Quad 0: Right, Quad 1: Down, Quad 2: Left, Quad 3: Up
            best_action = -1
            best_val = -float('inf')
            
            for next_node in allowed_actions:
                act_idx = self._node_to_action_idx(state[0]*1000, state[1]*1000, next_node)
                if q_values[act_idx] > best_val:
                    best_val = q_values[act_idx]
                    best_action = next_node
                    
            return best_action if best_action != -1 else random.choice(allowed_actions)

        def remember(self, state, action_node, reward, next_state, next_allowed_actions, done):
            act_idx = self._node_to_action_idx(state[0]*1000, state[1]*1000, action_node)
            self.memory.append((state, act_idx, reward, next_state, next_allowed_actions, done))
            if len(self.memory) > self.memory_max:
                self.memory.pop(0)

        def train(self):
            if len(self.memory) < self.batch_size:
                return
                
            batch = random.sample(self.memory, self.batch_size)
            
            states, actions, rewards, next_states, next_allowed_actions_list, dones = zip(*batch)
            
            states_t = torch.FloatTensor(np.array(states))
            actions_t = torch.LongTensor(actions).unsqueeze(1)
            rewards_t = torch.FloatTensor(rewards)
            next_states_t = torch.FloatTensor(np.array(next_states))
            dones_t = torch.FloatTensor(dones)
            
            # Current Q-values
            q_values = self.model(states_t).gather(1, actions_t).squeeze(1)
            
            # Target Q-values
            with torch.no_grad():
                next_q_values = self.target_model(next_states_t).numpy()
                max_next_q = []
                for i, next_allowed in enumerate(next_allowed_actions_list):
                    if not next_allowed or dones[i]:
                        max_next_q.append(0.0)
                    else:
                        # Max over allowed actions only
                        node_q = []
                        n_x, n_y = next_states[i][0]*1000, next_states[i][1]*1000
                        for node in next_allowed:
                            act_idx = self._node_to_action_idx(n_x, n_y, node)
                            node_q.append(next_q_values[i][act_idx])
                        max_next_q.append(max(node_q))
                        
                targets = rewards_t + self.gamma * torch.FloatTensor(max_next_q) * (1 - dones_t)
                
            loss = nn.MSELoss()(q_values, targets)
            self.optimizer.zero_grad()
            loss.backward()
            self.optimizer.step()
            
            if self.epsilon > self.epsilon_min:
                self.epsilon *= self.epsilon_decay

        def update_target_network(self):
            self.target_model.load_state_dict(self.model.state_dict())

        def _node_to_action_idx(self, ux: float, uy: float, v_node_id: int) -> int:
            """Maps neighboring node to one of 4 cardinal actions (0: Right, 1: Down, 2: Left, 3: Up)"""
            # Assume grids have standard relative node spacing:
            # Right: vx > ux, Down: vy > uy, Left: vx < ux, Up: vy < uy
            # u is start, v is target. We estimate action direction based on Node ID math as a fallback
            # We can simplify:
            # Let's say right: action 0, down: action 1, left: action 2, up: action 3
            # We represent grid node IDs (for a 6x6, nodes are 0..35)
            diff = v_node_id - int(ux / 200.0) - int(uy / 200.0) * 6  # standard grid spacing of 200m
            if diff == 1: return 0    # Right
            if diff == 6: return 1    # Down
            if diff == -1: return 2   # Left
            if diff == -6: return 3   # Up
            return random.randint(0, 3)

# ==========================================
# NUMPY FALLBACK (If PyTorch is absent)
# ==========================================
else:
    class DQNAgent:
        """NumPy implementation of DQN for extreme deployment robustness without torch dependency"""
        def __init__(self, state_size: int = 8, action_size: int = 4):
            self.state_size = state_size
            self.action_size = action_size
            self.epsilon = 0.2  # simple exploitation epsilon
            self.q_table: Dict[str, np.ndarray] = {}  # Q-Learning representing tabular approximation of states

        def get_state(self, u: int, dest: int, sim: VANETSimulator) -> np.ndarray:
            node_u = sim.nodes[u]
            node_d = sim.nodes[dest]
            # Simple discretized representations for tabular Q-learning
            dx = node_d.x - node_u.x
            dy = node_d.y - node_u.y
            dist = np.sqrt(dx**2 + dy**2)
            
            densities = []
            accident_nearby = 0
            for edge_id, edge in sim.edges.items():
                if edge.start_node == u:
                    densities.append(edge.density)
                    if edge.accident:
                        accident_nearby = 1
            avg_density = np.mean(densities) if densities else 0.0
            dens_bucket = int(avg_density * 4)  # 4 buckets: 0, 1, 2, 3
            
            # Simple state hash string
            state_key = f"{u}_{dest}_{dens_bucket}_{accident_nearby}"
            return state_key

        def act(self, state_key: str, allowed_actions: List[int]) -> int:
            if not allowed_actions:
                return -1
            if state_key not in self.q_table:
                self.q_table[state_key] = np.zeros(self.action_size)
                
            if np.random.rand() <= self.epsilon:
                return random.choice(allowed_actions)
                
            # Filter best Q-value action
            best_action = -1
            best_val = -float('inf')
            
            for next_node in allowed_actions:
                # Relative coordinate indexing
                act_idx = next_node % 4
                if self.q_table[state_key][act_idx] > best_val:
                    best_val = self.q_table[state_key][act_idx]
                    best_action = next_node
            return best_action if best_action != -1 else random.choice(allowed_actions)

        def remember(self, state, action_node, reward, next_state, next_allowed_actions, done):
            if state not in self.q_table:
                self.q_table[state] = np.zeros(self.action_size)
            if next_state not in self.q_table:
                self.q_table[next_state] = np.zeros(self.action_size)
                
            act_idx = action_node % 4
            # Direct Q-value update
            target = reward
            if not done and next_allowed_actions:
                next_vals = [self.q_table[next_state][n % 4] for n in next_allowed_actions]
                target += 0.95 * max(next_vals)
                
            self.q_table[state][act_idx] += 0.1 * (target - self.q_table[state][act_idx])

        def train(self):
            pass  # Tabular updates are done inside remember() inline

        def update_target_network(self):
            pass

# ==========================================
# HYBRID DQN-A* ROUTING ENGINE
# ==========================================
class HybridDQNAStarRouter:
    def __init__(self, agent: DQNAgent, sim: VANETSimulator):
        self.agent = agent
        self.sim = sim

    def compute_hybrid_path(self, start: int, dest: int, predictor_ref = None) -> List[int]:
        """
        Implements Hybrid DQN-A* routing algorithm.
        Edge cost is computed dynamically:
        Cost(u, v) = Static_Length(u, v) * (1.0 + alpha * density + beta * accident + gamma * predicted_congestion)
        """
        # Node open and closed sets
        open_set = {start}
        closed_set = set()
        
        g_score = {node: float('inf') for node in self.sim.nodes}
        g_score[start] = 0.0
        
        f_score = {node: float('inf') for node in self.sim.nodes}
        f_score[start] = self._heuristic(start, dest)
        
        came_from = {}
        
        while open_set:
            curr = min(open_set, key=lambda n: f_score[n])
            if curr == dest:
                # Path found, reconstruct it
                path = []
                temp = curr
                while temp in came_from:
                    path.append(temp)
                    temp = came_from[temp]
                path.append(start)
                path.reverse()
                return path
                
            open_set.remove(curr)
            closed_set.add(curr)
            
            # Analyze neighboring nodes via outward edges
            for edge_id, edge in self.sim.edges.items():
                if edge.start_node == curr:
                    neighbor = edge.end_node
                    if neighbor in closed_set:
                        continue
                        
                    # 1. Base edge length cost
                    base_cost = edge.length
                    
                    # 2. Add dynamic penalty factors based on local real-time traffic
                    density_penalty = 5.0 * (edge.density ** 2)
                    accident_penalty = 5000.0 if edge.accident else 0.0
                    
                    # 3. Add prediction dynamic penalty (Proactive Routing)
                    prediction_penalty = 0.0
                    if predictor_ref is not None:
                        pred_congestion = predictor_ref.predict_congestion(edge.id, self.sim)
                        prediction_penalty = 10.0 * (pred_congestion ** 2)
                        
                    # Calculate dynamic cost function
                    dynamic_cost = base_cost * (1.0 + density_penalty + accident_penalty + prediction_penalty)
                    
                    # 4. Integrate DQN agent's estimated state policy penalty
                    # DQN penalizes states with poor historical/learned performance
                    # A higher DQN reward estimate corresponds to lower routing penalty
                    if HAS_TORCH:
                        state = self.agent.get_state(curr, dest, self.sim)
                        try:
                            # Feed the state into DQN to get Q-values. If action matches neighbor's direction,
                            # incorporate the normalized Q value inverse as cost penalty.
                            state_t = torch.FloatTensor(state).unsqueeze(0)
                            with torch.no_grad():
                                q_vals = self.agent.model(state_t).numpy()[0]
                            act_idx = self.agent._node_to_action_idx(state[0]*1000, state[1]*1000, neighbor)
                            # Shift Q-values to be strictly positive for penalty modeling
                            # Lower Q-value = higher path penalty
                            dqn_penalty = max(0.0, 100.0 - q_vals[act_idx])
                            dynamic_cost += dqn_penalty * 2.0
                        except Exception:
                            pass
                            
                    tentative_g = g_score[curr] + dynamic_cost
                    
                    if neighbor not in open_set:
                        open_set.add(neighbor)
                    elif tentative_g >= g_score[neighbor]:
                        continue
                        
                    came_from[neighbor] = curr
                    g_score[neighbor] = tentative_g
                    f_score[neighbor] = g_score[neighbor] + self._heuristic(neighbor, dest)
                    
        return []  # No path found

    def _heuristic(self, node: int, dest: int) -> float:
        """Euclidean distance heuristic for A* in meters"""
        n1 = self.sim.nodes[node]
        n2 = self.sim.nodes[dest]
        return np.sqrt((n2.x - n1.x)**2 + (n2.y - n1.y)**2)
