import heapq
import math

# ฟังก์ชันคำนวณต้นทุนตามประเภทของเส้นทาง
def get_edge_weight(u, v, edge_type):
    dist_2d = math.sqrt((u[0]-v[0])**2 + (u[1]-v[1])**2)
    dz = abs(u[2] - v[2])
    
    if edge_type == "stairs":
        return float('inf')  # วีลแชร์ขึ้นบันไดไม่ได้
    
    if edge_type == "elevator":
        return 5 + dz  # มีค่าเสียเวลาในการรอลิฟต์ (Base cost = 5)
    
    if edge_type == "ramp":
        slope = (dz / dist_2d) * 100 if dist_2d > 0 else 0
        if slope > 8.33: return float('inf') # ชันเกินมาตรฐาน
        return dist_2d * (1 + (slope / 5)) # ยิ่งชันยิ่งต้องใช้แรงเยอะ
        
    return dist_2d # ทางราบปกติ

def a_star_advanced(graph, start, goal):
    pq = [(0, start)]
    g_score = {node: float('inf') for node in graph}
    g_score[start] = 0
    came_from = {}

    while pq:
        _, current = heapq.heappop(pq)

        if current == goal:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(start)
            return path[::-1]

        for neighbor, edge_info in graph[current].items():
            weight = get_edge_weight(current, neighbor, edge_info['type'])
            
            if weight == float('inf'): continue

            tentative_g = g_score[current] + weight
            if tentative_g < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                # 3D Heuristic
                h = math.sqrt(sum((a - b) ** 2 for a, b in zip(neighbor, goal)))
                heapq.heappush(pq, (tentative_g + h, neighbor))
    return None

# --- นิยามกราฟที่ซับซ้อน ---
# โครงสร้าง: { node: { neighbor: { 'type': 'ramp/stairs/path/elevator' } } }
complex_graph = {
    (0,0,0): {(5,0,0): {'type': 'path'}, (0,5,0): {'type': 'path'}},
    (5,0,0): {(5,5,0): {'type': 'path'}},
    (5,5,0): {(5,5,5): {'type': 'stairs'}}, # บันได (วีลแชร์จะเลี่ยงทางนี้)
    (0,5,0): {(0,5,5): {'type': 'ramp'}},   # ทางลาด (ระยะทาง 2D เท่าเดิมแต่ Z เปลี่ยน)
    (0,5,5): {(5,5,5): {'type': 'path'}},
    (5,5,5): {}
}

start_pos = (0,0,0)
goal_pos = (5,5,5)

result = a_star_advanced(complex_graph, start_pos, goal_pos)
print(f"เส้นทางนำทางวีลแชร์ข้ามชั้น: {result}")