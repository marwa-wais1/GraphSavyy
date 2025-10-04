from vertex import Vertex
from edge import Edge
from collections import deque
import heapq

class Graph:
    def __init__(self):
        self.vertices = {}
        self.edges = {}
        self.unique_edges = []
        self.adj_list = {}
        self.is_weighted = True
        self.is_directed = False

    def has_vertex(self, vertex_id):
        if vertex_id in self.vertices:
            return True
        return False
    
    def has_edge(self, u, v):
        for x, w in self.adj_list[u]:
            if x == v:
                return True
        return False
    
    def vertex_count(self):
        return len(self.vertices)

    def add_vertex(self, vertex):
        if vertex.id in self.vertices:
            print(f'Vertex {vertex.id} already added')
            return
        self.vertices[vertex.id] = vertex
        self.adj_list[vertex.id] = []

    def add_edge(self, start, end, weight=None, directed=False):
        self.is_weighted &= weight is not None
        self.is_directed |= directed
        if start in self.adj_list and end in self.adj_list:
            self.adj_list[start].append((end, weight))
            edge_tag = f"edge_{start}_{end}"
            self.edges[edge_tag] = Edge(start, end, weight, directed)
            self.unique_edges.append((start, end, weight, directed))
            if not directed:
                self.adj_list[end].append((start, weight))
                edge_tag = f"edge_{end}_{start}"
                self.edges[edge_tag] = Edge(end, start, weight, directed)
    
    def get_vertex(self, vertex_id):
        return self.vertices[vertex_id]
    
    def get_adjacency_list(self):
        return self.adj_list
    
    def get_adjacency_matrix(self):
        sorted_vertices = sorted(self.vertices)
        vertex_to_idx = {}
        for idx, vertex in enumerate(sorted_vertices):
            vertex_to_idx[vertex] = idx
        adj_mat = [[-1 for _ in range(len(sorted_vertices))]
                   for _ in range(len(sorted_vertices))]
        for vertex in sorted_vertices:
            for end, weight in self.adj_list[vertex]:
                adj_mat[vertex_to_idx[vertex]][vertex_to_idx[end]] = weight if weight is not None else 1
        return sorted_vertices, adj_mat

    def bfs(self):
        visited = set()
        log = []
        for vertex in self.vertices:
            if vertex in visited:
                continue
            queue = deque([vertex])

            log.append(f"Starting BFS from vertex {vertex}")
            while queue:
                current_vertex_id = queue.popleft()
                if current_vertex_id not in visited:
                    visited.add(current_vertex_id)
                    log.append(f"Vertex {current_vertex_id} is active")
                    log.append(f"Visiting the neighbors of {current_vertex_id}")

                    for neighbor,_ in self.adj_list[current_vertex_id]:
                        if neighbor not in visited and neighbor not in queue:
                            queue.append(neighbor)
                            log.append(f"Adding vertex {neighbor} to the queue")
                        elif neighbor in visited:
                            log.append(f"Vertex {neighbor} is already visited")
                        elif neighbor in queue:
                            log.append(f"Vertex {neighbor} is already in the queue")


                    log.append("Popping the queue")
                else:
                    log.append(f"Vertex {current_vertex_id} has already been visited")

        log.append("BFS execution completed")
        return log

    def dfs(self):
        visited = set()
        log = []

        def dfs_visit(vertex):
            log.append(f"Starting DFS from vertex {vertex}")
            log.append(f"Adding vertex {vertex} to the stack")
            stack = [vertex]
            while stack:
                current_vertex_id = stack.pop()
                log.append("Popping the stack")
                if current_vertex_id not in visited:
                    visited.add(current_vertex_id)
                    log.append(f"Vertex {current_vertex_id} is active")
                    log.append(f"Visiting the neighbors of {current_vertex_id}")

                    for neighbor, _ in self.adj_list[current_vertex_id]:
                        if neighbor not in visited and neighbor not in stack:
                            stack.append(neighbor)
                            log.append(f"Adding vertex {neighbor} to the stack")
                        elif neighbor in visited:
                            log.append(f"Vertex {neighbor} is already visited")
                        elif neighbor in stack:
                            log.append(f"Vertex {neighbor} is already in the stack")

        for vertex in self.vertices:
            if vertex not in visited:
                dfs_visit(vertex)

        log.append("DFS execution completed")
        return log


    def dijkstra(self, start_vertex):
        distances = {vertex: float('infinity') for vertex in self.vertices}
        distances[start_vertex] = 0
        priority_queue = [(0, start_vertex)]
        log = [f"Starting Dijkstra's algorithm from vertex {start_vertex}"]

        while priority_queue:
            current_distance, current_vertex = heapq.heappop(priority_queue)
            log.append(f"Processing vertex {current_vertex} with current distance {current_distance}")

            if current_distance > distances[current_vertex]:
                log.append(f"Current distance {current_distance} is greater than known distance {distances[current_vertex]}, skipping")
                continue

            for neighbor, weight in self.adj_list[current_vertex]:
                distance = current_distance + weight
                if distance < distances[neighbor]:
                    distances[neighbor] = distance
                    heapq.heappush(priority_queue, (distance, neighbor))
                    log.append(f"Updating distance for vertex {neighbor} to {distance}")
                    log.append(f"Adding vertex {neighbor} to the priority queue")

        log.append("Dijkstra's algorithm execution completed")
        return log
    
    def prim(self):
        start_vertex = next(iter(self.vertices))
        visited = set([start_vertex])
        total=0
        log = [f"Starting Prim's algorithm from vertex {start_vertex}"]
        log.append(f"Visiting vertex {start_vertex}")
        for to, weight in self.adj_list[start_vertex]:
            log.append(f"Adding edge ({start_vertex}, {to}) with weight {weight} to the priority queue")
        
        edges = [(weight, start_vertex, to) for to, weight in self.adj_list[start_vertex]]
        heapq.heapify(edges)

        while edges:
            weight, frm, to = heapq.heappop(edges)
            log.append(f"Processing the edge ({frm}, {to}) with weight {weight}")
            if to not in visited:
                visited.add(to)
                log.append(f"Adding edge ({frm}, {to}) with weight {weight} to the MST")
                total+=weight
                log.append(f"Visiting vertex {to}")

                for to_next, weight in self.adj_list[to]:
                    if to_next not in visited:
                        heapq.heappush(edges, (weight, to, to_next))
                        log.append(f"Adding edge ({to}, {to_next}) with weight {weight} to the priority queue")
            else:
                log.append(f"Vertex {to} already in MST")

        log.append(f"Prim's algorithm execution completed with total weight {total}")
        return log
    