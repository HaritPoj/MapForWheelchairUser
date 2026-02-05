import random
import math

class WheelchairABC:
    def __init__(self, graph, start, goal, population_size=20, max_iter=100):
        self.graph = graph
        self.start = start
        self.goal = goal
        self.pop_size = population_size
        self.max_iter = max_iter
        self.foods = []
        for _ in range(population_size):
            p = self.generate_random_path()
            if p: self.foods.append(p)
        self.fitness = [self.calculate_fitness(p) for p in self.foods]

    def get_weight(self, u, v):
        edge_info = self.graph.get(u, {}).get(v)
        if not edge_info: return float('inf')
        dist_2d = math.sqrt((u[0]-v[0])**2 + (u[1]-v[1])**2)
        dz = abs(u[2] - v[2])
        if edge_info['type'] == "stairs": return float('inf')
        if edge_info['type'] == "elevator": return 5 + dz
        if edge_info['type'] == "ramp":
            slope = (dz / dist_2d) * 100 if dist_2d > 0 else 0
            if slope > 8.33: return float('inf')
            return dist_2d * (1 + (slope / 5))
        return dist_2d

    def calculate_fitness(self, path):
        if not path or path[-1] != self.goal: return 0
        total_cost = 0
        for i in range(len(path) - 1):
            cost = self.get_weight(path[i], path[i+1])
            if cost == float('inf'): return 0
            total_cost += cost
        return 1 / (1 + total_cost)

    def generate_random_path(self):
        path = [self.start]
        curr = self.start
        for _ in range(10): 
            neighbors = list(self.graph.get(curr, {}).keys())
            if not neighbors: break
            curr = random.choice(neighbors)
            if curr not in path: path.append(curr)
            if curr == self.goal: return path
        return None

    def mutate_path(self, index):
        # สำหรับ Graph การ Mutate คือการสุ่มหาเส้นทางใหม่จากจุดเดิม
        new_path = self.generate_random_path()
        if new_path:
            new_fit = self.calculate_fitness(new_path)
            if new_fit > self.fitness[index]:
                self.foods[index] = new_path
                self.fitness[index] = new_fit

    def solve(self):
        best_path = None
        best_score = -1
        for _ in range(self.max_iter):
            for i in range(len(self.foods)):
                self.mutate_path(i)
            for i, score in enumerate(self.fitness):
                if score > best_score:
                    best_score = score
                    best_path = self.foods[i]
        return best_path

# --- ส่วนทดสอบ ---
complex_graph = {
    (0,0,0): {(5,0,0): {'type': 'path'}, (0,5,0): {'type': 'path'}},
    (5,0,0): {(5,5,0): {'type': 'path'}},
    (5,5,0): {(5,5,5): {'type': 'stairs'}}, 
    (0,5,0): {(0,5,5): {'type': 'ramp'}},  
    (0,5,5): {(5,5,5): {'type': 'path'}},
    (5,5,5): {}
}

def test_abc_performance(graph, start, goal):
    print("--- Starting ABC Test ---")
    solver = WheelchairABC(graph, start, goal, population_size=30, max_iter=50)
    result = solver.solve()
    if result:
        print(f"เส้นทางที่ผึ้งหาได้: {result}")
    else:
        print("ผึ้งหาทางไม่เจอ (ลองเพิ่ม Iteration หรือปรับ Graph)")

test_abc_performance(complex_graph, (0,0,0), (5,5,5))