import math
import random

def calculate_edge_coordinates(x1, y1, x2, y2, radius):
    """Calculate the coordinates where the line between two centers intersects the circle's circumference."""
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    if dist == 0:
        return x1, y1, x2, y2  # Avoid division by zero if both points are the same

    dx, dy = dx / dist, dy / dist  # Normalize

    # Calculate points on the circumference
    start_x, start_y = x1 + dx * radius, y1 + dy * radius
    end_x, end_y = x2 - dx * radius, y2 - dy * radius

    return start_x, start_y, end_x, end_y

def parse_bfs_log(log):
    frames = []
    visited = set()
    queue = []
    traversal = []
    active_vertex = None
    active_edges = []
    current_neighbor = None
    level = 0

    for entry in log:
        if "Starting BFS from vertex" in entry:
            active_vertex = entry.split()[-1]
            queue.append(active_vertex)
            level = 1
        elif "Vertex" in entry and "is active" in entry:
            active_vertex = entry.split()[1]
            current_neighbor = None
        elif "Visiting the neighbors of" in entry:
            current_neighbor = None
        elif "Adding vertex" in entry and "to the queue" in entry:
            vertex = entry.split()[2]
            queue.append(vertex)
            active_edges.append((active_vertex, vertex))
            current_neighbor = vertex
        elif "Vertex" in entry and "is in the queue" in entry:
            vertex = entry.split()[1]
            active_edges.append((active_vertex, vertex))
            current_neighbor = vertex
        elif "Vertex" in entry and "is already visited" in entry:
            vertex = entry.split()[1]
            active_edges.append((active_vertex, vertex))
            current_neighbor = vertex
        elif "Popping the queue" in entry:
            popped = queue.pop(0)
            visited.add(popped)
            traversal.append(popped)
            level += 1
        elif "BFS execution completed" in entry:
            active_vertex = None

        frame = {
            'active_vertex': active_vertex,
            'visited': list(visited),
            'active_edges': list(active_edges),
            'queue': list(queue),
            'traversal': list(traversal),
            'current_neighbor': current_neighbor,
            'level': level,
            'message' : entry
        }
        frames.append(frame)
        active_edges.clear()


    return frames

def parse_dfs_log(log):
    frames = []
    visited = set()
    stack = []
    traversal = []
    active_vertex = None
    active_edges = []
    current_neighbor = None
    level = 0

    for entry in log:
        if "Starting DFS from vertex" in entry:
            active_vertex = entry.split()[-1]
            level = 1
        elif "Vertex" in entry and "is active" in entry:
            active_vertex = entry.split()[1]
            current_neighbor = None
        elif "Visiting the neighbors of" in entry:
            current_neighbor = None
        elif "Adding vertex" in entry and "to the stack" in entry:
            vertex = entry.split()[2]
            stack.append(vertex)
            if active_vertex != vertex:
                active_edges.append((active_vertex, vertex))
            current_neighbor = vertex
        elif "Vertex" in entry and "is already visited" in entry:
            vertex = entry.split()[1]
            active_edges.append((active_vertex, vertex))
            current_neighbor = vertex
        elif ' is already in the stack' in entry:
            vertex = entry.split()[1]
            active_edges.append((active_vertex, vertex))
            current_neighbor = vertex
        elif "Popping the stack" in entry:
            popped = stack.pop()
            visited.add(popped)
            traversal.append(popped)
            level += 1
        elif "DFS execution completed" in entry:
            active_vertex = None

        frame = {
            'active_vertex': active_vertex,
            'visited': list(visited),
            'active_edges': list(active_edges),
            'queue': list(stack),
            'traversal': list(traversal),
            'current_neighbor': current_neighbor,
            'level': level,
            'message': entry
        }
        frames.append(frame)
        active_edges.clear()

    return frames

def parse_dijkstra_log(log):
    frames = []
    visited = set()
    priority_queue = []
    active_vertex = None
    distances = {}
    parents = {}
    message = ""

    for entry in log:
        active_edges = []
        current_neighbor = None
        if "Starting Dijkstra's algorithm from vertex" in entry:
            active_vertex = entry.split()[-1]
            priority_queue.append((0, active_vertex))
            priority_queue = sorted(priority_queue)
            distances[active_vertex] = 0
        elif "Processing vertex" in entry:
            priority_queue.pop(0)
            parts = entry.split()
            active_vertex = parts[2]
            message = entry
        elif "Updating distance for vertex" in entry:
            parts = entry.split()
            current_neighbor = parts[4]
            new_distance = int(parts[-1])
            distances[current_neighbor] = new_distance
            parents[current_neighbor] = active_vertex
            active_edges.append((active_vertex, current_neighbor))
            message = entry
        elif "Adding vertex" in entry and "to the priority queue" in entry:
            parts = entry.split()
            current_neighbor = parts[2]
            priority_queue.append((distances[current_neighbor], current_neighbor))
            priority_queue = sorted(priority_queue)
            message = entry
        elif "Current distance" in entry and "is greater than known distance" in entry:
            message = entry
        elif "Dijkstra's algorithm execution completed" in entry:
            active_vertex = None
            message = entry

        frame = {
            'active_vertex': active_vertex,
            'visited': list(visited),
            'active_edges': list(active_edges),
            'queue': list(priority_queue),
            'current_neighbor': current_neighbor,
            'distances': dict(distances),
            'parents' : dict(parents),
            'message': message
        }
        frames.append(frame)
        active_edges.clear()

    return frames

def parse_prim_log(log):
    frames = []
    visited = set()
    priority_queue = []
    active_vertex = None
    mst_edges = []
    message = ""

    for entry in log:
        active_edges = []
        current_neighbor = None
        if "Starting Prim's algorithm from vertex" in entry:
            active_vertex = entry.split()[-1]
            visited.add(active_vertex)
            message = entry
        elif "Processing" in entry:
            priority_queue.pop(0)
            message = entry
        elif "already" in entry:
            message = entry
        elif "Adding edge" in entry and "MST" in entry:
            parts = entry.split()
            frm = parts[2][1]
            to = parts[3][0]
            weight = int(parts[6])
            mst_edges.append((frm, to, weight))
            visited.add(to)
            active_edges.append((frm, to))
            message = entry
        elif "Visiting vertex" in entry:
            parts = entry.split()
            active_vertex = parts[2]
            message = entry
        elif "Adding edge" in entry and "to the priority queue" in entry:
            parts = entry.split()
            to = parts[2][1]
            to_next = parts[3][0]
            current_neighbor = to_next
            weight = int(parts[6])
            active_edges.append((to, to_next))
            priority_queue.append((weight, to, to_next))
            priority_queue = sorted(priority_queue)
            message = entry
        elif "Prim's algorithm execution completed" in entry:
            active_vertex = None
            message = entry

        frame = {
            'active_vertex': active_vertex,
            'visited': list(visited),
            'active_edges': list(active_edges),
            'queue': list(priority_queue),
            'current_neighbor': current_neighbor,
            'mst_edges': list(mst_edges),
            'message': message
        }
        frames.append(frame)
        active_edges.clear()

    return frames



def fruchterman_reingold(graph, iterations, width, height, gravity=1, speed=0.1):
    def distance(p1, p2):
        return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)

    def attractive_force(dist, k):
        return dist ** 2 / k

    def repulsive_force(dist, k):
        return k ** 2 / dist
    random.seed(7)
    positions = {node: (random.uniform(0, width), random.uniform(0, height)) for node in graph}
    k = math.sqrt(width*height / len(graph))

    for _ in range(iterations):
        disp = {node: [0, 0] for node in graph}

        for v in graph:
            for u in graph:
                if u != v:
                    delta = (positions[v][0] - positions[u][0], positions[v][1] - positions[u][1])
                    dist = distance(positions[v], positions[u])
                    if dist > 0:
                        force = repulsive_force(dist, k)
                        disp[v][0] += (delta[0] / dist) * force
                        disp[v][1] += (delta[1] / dist) * force

        for v in graph:
            for u in graph[v]:
                delta = (positions[v][0] - positions[u][0], positions[v][1] - positions[u][1])
                dist = distance(positions[v], positions[u])
                if dist > 0:
                    force = attractive_force(dist, k)
                    disp[v][0] -= (delta[0] / dist) * force
                    disp[v][1] -= (delta[1] / dist) * force

        for v in graph:
            disp[v][0] -= gravity * (positions[v][0] - width / 2)
            disp[v][1] -= gravity * (positions[v][1] - height / 2)

            length = max(0.1, distance((0, 0), disp[v]))
            positions[v] = (
                min(width, max(0, positions[v][0] + (disp[v][0] / length) * speed)),
                min(height, max(0, positions[v][1] + (disp[v][1] / length) * speed))
            )
    
    return positions


def calculate_positions(data):
    graph = {}
    for vertex in data['vertices']:
        graph[vertex] = []
    
    for edge in data['edges']:
        graph[edge['from']].append(edge['to'])
        graph[edge['to']].append(edge['from'])
    return fruchterman_reingold(graph, 20000, 300,100)
