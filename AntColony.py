import math
import random

class AntColonyWheelchair:
    def __init__(self, graph, start, goal, n_ants=10, n_iterations=50, alpha=1, beta=2, evaporation=0.5):
        self.graph = graph
        self.start = start
        self.goal = goal
        self.n_ants = n_ants
        self.n_iterations = n_iterations
        self.alpha = alpha 
        self.beta = beta   
        self.evaporation = evaporation
        self.pheromone = {(u, v): 1.0 for u in graph for v in graph[u]}

    def get_weight(self, u, v):
        edge_info = self.graph[u][v]
        # คำนวณ Euclidean distance แบบไม่ใช้ numpy
        dist_2d = math.sqrt((u[0]-v[0])**2 + (u[1]-v[1])**2)
        dz = abs(u[2] - v[2])
        
        if edge_info['type'] == "stairs": return float('inf')
        if edge_info['type'] == "elevator": return 10 + dz
        if edge_info['type'] == "ramp":
            if dist_2d == 0: return float('inf')
            slope = (dz / dist_2d) * 100
            if slope > 8.33: return float('inf')
            return dist_2d * (1 + (slope / 5))
        return dist_2d

    def run(self):
        best_path, best_dist = None, float('inf')
        for _ in range(self.n_iterations):
            paths = []
            for _ in range(self.n_ants):
                path = self.find_path()
                if path and path[-1] == self.goal:
                    d = sum(self.get_weight(path[i], path[i+1]) for i in range(len(path)-1))
                    paths.append((path, d))
                    if d < best_dist:
                        best_dist, best_path = d, path
            
            for key in self.pheromone: self.pheromone[key] *= (1 - self.evaporation)
            for path, d in paths:
                for i in range(len(path)-1):
                    self.pheromone[(path[i], path[i+1])] += (1.0 / d)
        return best_path, best_dist

    def find_path(self):
        path, curr, visited = [self.start], self.start, {self.start}
        while curr != self.goal:
            neighbors = [n for n in self.graph[curr] if n not in visited]
            if not neighbors: break
            
            # คำนวณความน่าจูงใจ (Desirability)
            vals, choices = [], []
            for n in neighbors:
                w = self.get_weight(curr, n)
                if w == float('inf'): continue
                tau = self.pheromone[(curr, n)] ** self.alpha
                eta = (1.0 / w) ** self.beta
                vals.append(tau * eta)
                choices.append(n)
            
            if not vals: break
            next_node = random.choices(choices, weights=vals)[0]
            path.append(next_node); visited.add(next_node); curr = next_node
        return path

# ทดสอบรัน
complex_graph = {
    (0,0,0): {(5,0,0): {'type': 'path'}, (0,5,0): {'type': 'path'}},
    (5,0,0): {(5,5,0): {'type': 'path'}},
    (5,5,0): {(5,5,5): {'type': 'stairs'}}, 
    (0,5,0): {(0,5,5): {'type': 'ramp'}},
    (0,5,5): {(5,5,5): {'type': 'path'}},
    (5,5,5): {}
}

aco = AntColonyWheelchair(complex_graph, (0,0,0), (5,5,5))
path, dist = aco.run()
print(f"เส้นทาง: {path}\nต้นทุน: {dist:.2f}")