import os
import random
import numpy as np
from typing import Dict, List, Tuple
from backend.simulator import VANETSimulator, Edge

HAS_SKLEARN = False
try:
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.neural_network import MLPRegressor
    HAS_SKLEARN = True
except ImportError:
    pass

class TrafficPredictor:
    def __init__(self):
        self.is_trained = False
        self.feature_history: List[np.ndarray] = []
        self.label_history: List[float] = []
        self.max_history = 1000
        
        # Analytical fallback parameters for weighted linear-exponential prediction
        # Represents weights: [current_density, neighbor_density, accident_status, speed_ratio]
        self.weights = np.array([0.5, 0.25, 0.8, -0.2], dtype=np.float32)
        self.bias = 0.1
        
        if HAS_SKLEARN:
            # Random Forest Regressor for robust multi-factor prediction
            self.model = RandomForestRegressor(n_estimators=50, max_depth=6, random_state=42)


    def collect_data_point(self, edge_id: str, sim: VANETSimulator):
        """
        Gathers features from the simulator to build training datasets:
        Features: [density, speed_limit_ratio, accident_status, downstream_avg_density, time_of_day]
        Label: Future density (simulated as current density + random fluctuation or transition logic)
        """
        edge = sim.edges[edge_id]
        
        # Calculate downstream average density
        downstream_nodes = [edge.end_node]
        downstream_densities = []
        for e_id, e in sim.edges.items():
            if e.start_node in downstream_nodes:
                downstream_densities.append(e.density)
        avg_down_density = np.mean(downstream_densities) if downstream_densities else 0.0
        
        features = np.array([
            edge.density,
            edge.current_speed / edge.speed_limit,
            1.0 if edge.accident else 0.0,
            avg_down_density,
            (sim.sim_time % 3600.0) / 3600.0  # Normalized cyclic hourly factor
        ], dtype=np.float32)
        
        # Future density label approximation (current density + flow changes)
        future_density = min(1.0, max(0.0, edge.density + 0.1 * (avg_down_density - edge.density) + random.uniform(-0.05, 0.05)))
        
        self.feature_history.append(features)
        self.label_history.append(future_density)
        
        # Limit history buffer
        if len(self.feature_history) > self.max_history:
            self.feature_history.pop(0)
            self.label_history.pop(0)

    def train_predictor(self) -> bool:
        """Trains the prediction model based on collected simulation logs"""
        if len(self.feature_history) < 100:
            return False  # Need minimum baseline data
            
        X = np.array(self.feature_history)
        y = np.array(self.label_history)
        
        if HAS_SKLEARN:
            try:
                self.model.fit(X, y)
                self.is_trained = True
                return True
            except Exception:
                return False
        else:
            # Pure NumPy Analytical least squares fitting representation: X * W = Y
            # Using ridge/regularized linear regression solver
            try:
                # Add column of ones for bias
                X_b = np.hstack([X, np.ones((X.shape[0], 1))])
                # Ridge regression formula: W = (X^T * X + lambda * I)^-1 * X^T * Y
                lmbda = 0.1
                I = np.eye(X_b.shape[1])
                W = np.linalg.inv(X_b.T.dot(X_b) + lmbda * I).dot(X_b.T).dot(y)
                
                self.weights = W[:-1]
                self.bias = W[-1]
                self.is_trained = True
                return True
            except Exception:
                return False

    def predict_congestion(self, edge_id: str, sim: VANETSimulator) -> float:
        """
        Infers future congestion (density) 5 minutes ahead for proactive routing.
        Returns predicted congestion index (0.0 to 1.0)
        """
        edge = sim.edges[edge_id]
        
        # Collect instantaneous features
        downstream_nodes = [edge.end_node]
        downstream_densities = []
        for e_id, e in sim.edges.items():
            if e.start_node in downstream_nodes:
                downstream_densities.append(e.density)
        avg_down_density = np.mean(downstream_densities) if downstream_densities else 0.0
        
        features = np.array([
            edge.density,
            edge.current_speed / edge.speed_limit,
            1.0 if edge.accident else 0.0,
            avg_down_density,
            (sim.sim_time % 3600.0) / 3600.0
        ], dtype=np.float32)
        
        if HAS_SKLEARN and self.is_trained:
            try:
                pred = self.model.predict(features.reshape(1, -1))[0]
                return float(max(0.0, min(1.0, pred)))
            except Exception:
                pass
                
        # Mathematical analytical fallback prediction
        pred = np.dot(features[:4], self.weights[:4]) + self.bias
        # Force analytical bounds
        if edge.accident:
            pred = max(pred, 0.95)  # blockages guarantees high congestion
        return float(max(0.0, min(1.0, pred)))
