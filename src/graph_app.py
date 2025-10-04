import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import json
from graph import Graph, Vertex
import random, math
from tooltip import ToolTip
from my_utils import calculate_edge_coordinates, parse_bfs_log, parse_dfs_log, parse_dijkstra_log, parse_prim_log, calculate_positions
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas as pdf_canvas
from PIL import Image, ImageDraw
import subprocess
import tempfile
import textwrap
from datetime import datetime

class WaitingDialog:
    def __init__(self, parent):
        self.top = tk.Toplevel(parent)
        self.top.title("Please Wait")
        self.top.geometry("300x100")
        self.top.transient(parent)
        self.top.grab_set()

        label = tk.Label(self.top, text="Exporting results, please wait...")
        label.pack(pady=20)

        self.progress = ttk.Progressbar(self.top, mode='indeterminate')
        self.progress.pack(pady=10)
        self.progress.start()

    def close(self):
        self.progress.stop()
        self.top.destroy()

class GraphApp:
    def __init__(self, master):
        self.master = master
        master.title("Graph Visualizer")
        screen_width = master.winfo_screenwidth()
        screen_height = master.winfo_screenheight()
        master.geometry(f"{screen_width}x{screen_height}")

        self.graph = Graph()
        self.max_vertex = 16
        
        self.control_frame = tk.Frame(master, bg="#FFEEA9")
        self.control_frame.pack(side=tk.LEFT, fill=tk.Y)

        self.entry_vertex = tk.Entry(self.control_frame)
        self.entry_vertex.pack(pady=5, padx=5)
        self.add_vertex_button = tk.Button(self.control_frame, text="Add Vertex", command=self.add_vertex)
        self.add_vertex_button.pack(pady=5, padx=5)

        self.entry_u = tk.Entry(self.control_frame)
        self.entry_u.pack(pady=5, padx=5)
        self.entry_u.insert(0, "")

        self.entry_v = tk.Entry(self.control_frame)
        self.entry_v.pack(pady=5, padx=5)
        self.entry_v.insert(0, "")

        self.directed_var = tk.BooleanVar()
        self.checkbox_directed = tk.Checkbutton(self.control_frame, text="Directed", variable=self.directed_var)
        self.checkbox_directed.pack(pady=5, padx=5)

        self.weighted_var = tk.BooleanVar()
        self.checkbox_weighted = tk.Checkbutton(self.control_frame, text="Weighted", variable=self.weighted_var, command=self.toggle_weight_entry)
        self.checkbox_weighted.pack(pady=5, padx=5)

        self.entry_weight = tk.Entry(self.control_frame)
        self.entry_weight.pack(pady=5, padx=5)
        self.entry_weight.insert(0, "")
        self.entry_weight.pack_forget()

        self.add_edge_button = tk.Button(self.control_frame, text="Add Edge", command=self.add_edge)
        self.add_edge_button.pack(pady=5, padx=5)
        
        self.load_button = tk.Button(self.control_frame, text="Load Graph", command=self.load_graph)
        self.load_button.pack(pady=5, padx=5)
        
        self.save_button = tk.Button(self.control_frame, text="Save Graph", command=self.save_graph)
        self.save_button.pack(pady=5, padx=5)

        tooltip_text = "Click to load a graph from a JSON file. Ensure the file is formatted with 'vertices' and 'edges'."
        self.tooltip = ToolTip(self.load_button)
        self.load_button.bind('<Enter>', lambda e: self.tooltip.show_tip(tooltip_text))
        self.load_button.bind('<Leave>', lambda e: self.tooltip.hide_tip())

        self.next_phase_button = tk.Button(self.control_frame, text="To Algorithm Phase", command=self.to_algorithm_phase)
        self.next_phase_button.pack(pady=5, padx=5)

        self.canvas = tk.Canvas(master, bg="#FEFFD2")
        self.canvas.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.master.update_idletasks()
        self.width = self.canvas.winfo_width()
        self.height =self.canvas.winfo_height()
        self.graph_rect_0 = (int(self.width/60), int(self.height/50)) 
        self.graph_rect_1 = (int(59*self.width/60), int(self.height/2))
        self.canvas.create_rectangle(self.graph_rect_0[0],
                                self.graph_rect_0[1],
                                self.graph_rect_1[0],
                                self.graph_rect_1[1],
                                outline='#FFBF78', width=4)
        self.graph_zone_x = (self.graph_rect_0[0]+20, self.graph_rect_1[0]-20)
        self.graph_zone_y = (self.graph_rect_0[1]+20, self.graph_rect_1[1]-20)
        master.bind('<Delete>', self.delete_selected_vertex)

        self.selected_vertex = None
        self.phase = 'edit'

    def show_click_message(self, event=None):
        message = "Load a graph JSON file with the following format:\n\n"
        message += "{'vertices': ['A', 'B', 'C'], 'edges': [{'from': 'A', 'to': 'B', 'weight': 1, 'directed': False}]}\n\n\n"
        message += "The 'weight' and 'directed' attributes are optional.\n\n"
        message += "By default, the graph is undirected and unweighted.\n\n"
        messagebox.showinfo("How to Load Graph", message)
        self.load_graph()

    def toggle_weight_entry(self):
        if self.weighted_var.get():
            self.add_edge_button.pack_forget()
            self.load_button.pack_forget()
            self.save_button.pack_forget()
            self.next_phase_button.pack_forget()
            self.entry_weight.pack(pady=5, padx=5)
            self.add_edge_button.pack(pady=5, padx=5)
            self.load_button.pack(pady=5, padx=5)
            self.save_button.pack(pady=5, padx=5)
            self.next_phase_button.pack(pady=5, padx=5)
        else:
            self.entry_weight.pack_forget()

    def add_vertex(self):
        vertex_id = self.entry_vertex.get()
        self.entry_vertex.delete(0, tk.END)
        if self.graph.vertex_count() > self.max_vertex:
            messagebox.showerror('Error', f"The maximum number of vertices is {self.max_vertex}.")
            return
        if len(vertex_id) != 1:
            messagebox.showerror('Error', "The name of a vertex should be of length 1.")
            return
        if not vertex_id.isalnum():
            messagebox.showerror('Error', "The name of a vertex should be alphanumerical.")
            return
        if self.graph.has_vertex(vertex_id):
            messagebox.showerror('Error', f"Vertex {vertex_id} has already been added.")
            return
        vertex = Vertex(vertex_id)
        vertex.set_position(random.randint(self.graph_zone_x[0], self.graph_zone_x[1]),
                            random.randint(self.graph_zone_y[0], self.graph_zone_y[1]))
        self.graph.add_vertex(vertex)
        self.draw_vertex(vertex)

    def add_edge(self):
        u = self.entry_u.get()
        self.entry_u.delete(0, tk.END)
        if not self.graph.has_vertex(u):
            messagebox.showerror('Error', f"Vertex {u} is not in the graph.")
            return
        v = self.entry_v.get()
        self.entry_v.delete(0, tk.END)
        if not self.graph.has_vertex(v):
            messagebox.showerror('Error', f"Vertex {u} is not in the graph.")
            return
        if self.graph.has_edge(u,v):
            messagebox.showerror('Error', f"An edge between {u} and {v} already exists.")
            return
        directed = self.directed_var.get()
        weighted = self.weighted_var.get()
        x = None
        if weighted:
            weight = self.entry_weight.get()
            self.entry_weight.delete(0, tk.END)
            try:
                x = int(weight)
                if x < 1 or x > 99:
                    raise
            except:
                messagebox.showerror('Error', f"Enter a valid weight between 1 and 99")
                return
        self.graph.add_edge(u, v, x, directed)
        self.draw_edge(u, v)

    def draw_vertex(self, vertex):
        x, y = vertex.x, vertex.y
        oval_id = self.canvas.create_oval(x-20, y-20, x+20, y+20, fill='#3ABEF9', tags=f"{vertex.id}_oval")
        vertex.canvas_oval_id = oval_id
        label_id = self.canvas.create_text(x, y, text=vertex.id, tags=f"{vertex.id}_label", fill="#FFBF78", font=("Arial", 22,'bold'))
        vertex.canvas_label_id = label_id
        self.canvas.tag_bind(f"{vertex.id}_oval", '<Button-1>', self.select_vertex)
        self.canvas.tag_bind(f"{vertex.id}_oval", '<B1-Motion>', self.move_vertex)
        self.canvas.tag_bind(f"{vertex.id}_label", '<Button-1>', self.select_vertex)
        self.canvas.tag_bind(f"{vertex.id}_label", '<B1-Motion>', self.move_vertex)

    def draw_edge(self, start, end, color='#6DA4AA'):
        start_vertex = self.graph.vertices[start]
        end_vertex = self.graph.vertices[end]
        edge = self.graph.edges[f"edge_{start}_{end}"]
        if f"edge_{end}_{start}" in self.graph.edges:
            rev_edge = self.graph.edges[f"edge_{end}_{start}"]
        else:
            rev_edge = None
        sx, sy, ex, ey = calculate_edge_coordinates(
        start_vertex.x, start_vertex.y,
        end_vertex.x, end_vertex.y,
        20)
        options = {
            "fill": color,
            "width" : 3,
            "tags": f"edge_{start}_{end}"
        }

        if edge.directed:
            options["arrow"] = tk.LAST
            options["arrowshape"] = (20, 24, 10)

        edge.canvas_line_id = self.canvas.create_line(
            sx, sy, ex, ey, **options
        )
        self.canvas.tag_bind(f"{start}_{end}", '<Button-1>', self.select_vertex)

        if edge.weight is not None and not edge.label_drawn and (not rev_edge or not rev_edge.label_drawn):
            mid_x = (start_vertex.x + end_vertex.x) / 2
            mid_y = (start_vertex.y + end_vertex.y) / 2 
            dx = end_vertex.x - start_vertex.x
            dy = end_vertex.y - start_vertex.y
            length = math.sqrt(dx**2 + dy**2)
            if length != 0:
                dx /= length
                dy /= length
            perpendicular_dx = -dy
            perpendicular_dy = dx
            mid_x += perpendicular_dx * 10
            mid_y += perpendicular_dy * 10
            edge.label_id = self.canvas.create_text(mid_x, mid_y, text=str(edge.weight), fill="#9B3922", font=("Arial", 18, 'bold'))
            edge.label_drawn = True
        self.canvas.tag_bind(f"edge_{start}_{end}", '<Button-1>', self.select_vertex)


    def load_graph(self):
        def convert_position(zone, pos, scale):
            end = zone[1]
            start = zone[0]
            return int((pos * (end-start))/scale) + start
        file_path = filedialog.askopenfilename(filetypes=[("JSON Files", "*.json")])
        if not file_path:
            return
        try:
            with open(file_path, 'r') as file:
                data = json.load(file)

            self.graph = Graph()
            self.canvas.delete("all")
            self.canvas.create_rectangle(self.graph_rect_0[0],
                            self.graph_rect_0[1],
                            self.graph_rect_1[0],
                            self.graph_rect_1[1],
                            outline='#FFBF78', width=4)
            positions = calculate_positions(data)
            if len(data["vertices"]) > 15:
                raise
            for vertex in data["vertices"]:
                new_vertex = Vertex(vertex)
                new_vertex.set_position(convert_position(self.graph_zone_x, positions[vertex][0], 300),
                                        convert_position(self.graph_zone_y, positions[vertex][1], 100))
                self.graph.add_vertex(new_vertex)
                self.draw_vertex(new_vertex)

            for edge in data["edges"]:
                directed = edge.get("directed", False)
                weight = edge.get("weight")
                self.graph.add_edge(edge["from"], edge["to"], weight=weight, directed=directed)
                self.draw_edge(edge["from"], edge["to"])
        except:
            messagebox.showerror('Error', "Invalid File")
            return

    def save_graph(self):
        try:
            vertices = []
            for vertex_id, vertex in self.graph.vertices.items():
                vertices.append(vertex_id)

            edges = []
            for u, v, weight, directed in self.graph.unique_edges:
                edges.append({
                    "from": u,
                    "to": v,
                    "weight": weight,
                    "directed": directed
                })

            data = {
                "vertices": vertices,
                "edges": edges
            }

            file_path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON Files", "*.json")])
            if not file_path:
                return

            with open(file_path, 'w') as file:
                json.dump(data, file, indent=4)

            messagebox.showinfo('Success', "Graph saved successfully")
        except Exception as e:
            messagebox.showerror('Error', f"Failed to save graph: {e}")
    
    def select_vertex(self, event):
        if self.phase == 'algorithm':
            return
        tags = self.canvas.gettags(event.widget.find_closest(event.x, event.y))
        if tags:
            if tags[0][-1] == 'l':
                vertex_id = tags[0].split('_')[0]
                self.selected_vertex = self.graph.vertices.get(vertex_id, None)
                self.selected_edge = None
            else:
                edge_ids = tags[0].split('_')[1:]
                self.selected_edge = (edge_ids[0], edge_ids[1])
                self.selected_vertex = None 

    def move_vertex(self, event):
        if self.phase == 'algorithm':
            return
        vertex = self.selected_vertex
        if vertex:
            new_x = min(max(event.x, self.graph_zone_x[0]),self.graph_zone_x[1])
            new_y = min(max(event.y, self.graph_zone_y[0]),self.graph_zone_y[1])
            vertex.set_position(new_x, new_y)
            self.canvas.coords(vertex.canvas_oval_id, new_x-20, new_y-20, new_x+20, new_y+20)
            self.canvas.coords(vertex.canvas_label_id, new_x, new_y)
            self.update_edges(vertex.id)

    def update_edges(self, vertex_id):
        for connected_vertex, _ in self.graph.adj_list[vertex_id]:
            self.redraw_edge(vertex_id, connected_vertex)
        for start, ends in self.graph.adj_list.items():
            for end, weight in ends:
                if end == vertex_id:
                    self.redraw_edge(start, vertex_id)

    def redraw_edge(self, start, end, color='#6DA4AA'):
        edge_tag = f"edge_{start}_{end}"
        edge = self.graph.edges[edge_tag]
        self.canvas.delete(edge.canvas_line_id)
        if edge.weight is not None:
            self.canvas.delete(edge.label_id)
            edge.label_drawn = False
        self.draw_edge(start, end, color)
    
    def delete_vertex(self, vertex_id):
        if self.phase == 'algorithm':
            return
        vertex = self.graph.vertices.pop(vertex_id, None)
        if vertex:
            self.canvas.delete(vertex.canvas_oval_id)
            self.canvas.delete(vertex.canvas_label_id)
            edges_to_remove = list(self.graph.adj_list[vertex_id])
            incident_edges = []
            for start, ends in self.graph.adj_list.items():
                for end, _ in ends:
                    if end == vertex_id:
                        incident_edges.append((start, end))
            for connected_vertex, _ in edges_to_remove:
                self.delete_edge(vertex_id, connected_vertex)
            for u, v in incident_edges:
                self.delete_edge(u, v)
            del self.graph.adj_list[vertex_id]
            for start, ends in self.graph.adj_list.items():
                ends[:] = [(end, weight) for end, weight in ends if end != vertex_id]
            self.selected_vertex = None

    def delete_edge(self, start, end):
        if self.phase == 'algorithm':
            return
        edge_tag = f"edge_{start}_{end}"
        edge = self.graph.edges.pop(edge_tag, None)
        if edge:
            self.canvas.delete(edge.canvas_line_id)
            if edge.weight is not None:
                self.canvas.delete(edge.label_id)
            self.graph.adj_list[start] = [(v, w) for v, w in self.graph.adj_list[start] if v != end]
            self.graph.adj_list[end] = [(v, w) for v, w in self.graph.adj_list[end] if v != start]
            self.graph.unique_edges = [(v, u, w, d) for (v, u, w, d) 
                                       in self.graph.unique_edges 
                                       if not ((v == start and u == end) or (u == start and v == end))]

    def delete_selected_vertex(self, event):
        if self.selected_vertex:
            self.delete_vertex(self.selected_vertex.id)
        if self.selected_edge:
            self.delete_edge(self.selected_edge[0], self.selected_edge[1])

    def capture_canvas(self):
        self.canvas.update()
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        # Create a temporary PostScript file
        ps_file = tempfile.NamedTemporaryFile(suffix=".ps", delete=False)
        self.canvas.postscript(file=ps_file.name, colormode='color', pagewidth=width, pageheight=height)

        # Open the PostScript file with Pillow
        image = Image.open(ps_file.name)

        # Convert to RGB format
        image = image.convert('RGB')

        # Resize the image to fit the canvas dimensions
        image = image.resize((width, height), Image.LANCZOS)

        return image

    def save_frames_as_images(self):
        image_paths = []
        for i in range(len(self.frames)):
            self.display_frame(i) 
            image = self.capture_canvas()
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as temp_img:
                image.save(temp_img, format='PNG')
                image_paths.append(temp_img.name)
        return image_paths
    

    def export_to_pdf(self, pdf_filename):
        waiting_dialog = WaitingDialog(self.master)
        self.master.update_idletasks()
    
        try:
            image_paths = self.save_frames_as_images()
            image_list = []
    
            for img_path in image_paths:
                image = Image.open(img_path).convert('RGB')
                image_list.append(image)
    
            if image_list:
                image_list[0].save(pdf_filename, save_all=True, append_images=image_list[1:])
    
        finally:
            waiting_dialog.close()


    def to_algorithm_phase(self):
        self.control_frame.pack_forget()

        self.setup_algorithm_selection()
        self.phase = "algorithm"
        self.canvas.create_rectangle(self.graph_rect_1[0] // 2.5 + 10,
                                self.graph_rect_1[1] + 10,
                                self.graph_rect_1[0],
                                self.height - 10,
                                outline='#FFBF78', width=4)
        self.algo_x_offset = self.graph_rect_1[0] // 2.5 + 20
        self.algo_y_offset = self.graph_rect_1[1] + 20
        self.adj_list_x_off = self.graph_rect_0[0] + 10
        self.adj_list_y_off = self.graph_rect_1[1] + 20
        self.adj_mat_x_off = 0
        self.adj_mat_y_off = self.graph_rect_1[1] + 20
        self.canvas.create_rectangle(self.graph_rect_0[0],
                                self.graph_rect_1[1] + 10,
                                self.graph_rect_1[0] // 2.5,
                                self.height - 10,
                                outline='#FFBF78', width=4)
        self.adj_list_x_off = self.graph_rect_0[0] + 10
        self.adj_list_y_off = self.graph_rect_1[1] + 20
        self.adj_mat_x_off = 0
        self.adj_mat_y_off = self.graph_rect_1[1] + 20
        self.draw_adjacency_list()
        self.draw_adjacency_matrix()

    def draw_adjacency_list(self):
        adj_list = self.graph.get_adjacency_list()
        x_offset = self.adj_list_x_off
        y_offset = self.adj_list_y_off
        radius = min(20, ((self.height - 10 - self.graph_rect_1[1]-10)//(3*len(adj_list))))
        
        self.canvas.create_text(x_offset, y_offset, anchor=tk.NW, text="Adjacency List:",fill='#F2613F',font=("Helvetica", 22, 'bold'))
        y_offset += 60
        x_offset += 20

        sorted_vertices = sorted(self.graph.vertices)
        for vertex in sorted_vertices:
            y = y_offset
            self.canvas.create_oval(x_offset, y - radius, x_offset + 2 * radius, y + radius, fill="#F6D776")
            self.canvas.create_text(x_offset + radius, y, text=vertex, fill="#F2613F", font=("Helvetica", 14, 'bold'))
            x = x_offset + 3 * radius
            last_x = x_offset + radius
            for neighbor, weight in adj_list[vertex]:
                self.canvas.create_line(last_x + radius, y, x, y, arrow=tk.LAST)
                self.canvas.create_oval(x, y - radius, x + 2 * radius, y + radius, fill="#6DA4AA")
                self.canvas.create_text(x + radius, y, text=neighbor,fill='#F2613F', font=("Helvetica", 14, 'bold'))
                last_x = x + radius
                self.adj_mat_x_off = max(self.adj_mat_x_off, x + 100)
                x += 3 * radius
            y_offset += 2.5 * radius

    def draw_adjacency_matrix(self):
        vertices, adj_matrix = self.graph.get_adjacency_matrix()
        x_offset = self.adj_mat_x_off
        y_offset = self.adj_mat_y_off

        cell_size = min(30,  ((self.width // 6)//(len(vertices)) + 1))

        self.canvas.create_text(x_offset, y_offset, anchor=tk.NW, text="Adjacency Matrix:", fill = '#F2613F', font=("Helvetica", 22, 'bold'))
        y_offset += 60
 
        for i, row in enumerate(adj_matrix):
            for j, val in enumerate(row):
                x = x_offset + j * cell_size
                y = y_offset + i * cell_size
                color = "#6DA4AA" if val != -1 else "#F6D776"
                self.canvas.create_rectangle(x, y, x + cell_size, y + cell_size, fill=color, outline="black")
                self.canvas.create_text(x + cell_size / 2, y + cell_size / 2, text=str(val) if val != -1 else 'X', font=("Helvetica", 14))

        y_offset -= 20
        for i, vertex in enumerate(vertices):
            x = x_offset + i * cell_size
            self.canvas.create_text(x + cell_size / 2, y_offset + 10, text=vertex, font=("Helvetica", 14,'bold'))

        x_offset -= 20
        y_offset += 30
        for i, vertex in enumerate(vertices):
            y = y_offset + i * cell_size
            self.canvas.create_text(x_offset, y + cell_size / 4, text=vertex, font=("Helvetica", 14,'bold'))

    def setup_algorithm_selection(self):
        self.algorithm_label = tk.Label(self.master, text="Select an algorithm:")
        self.algorithm_label.pack()

        self.algorithm_options = ["BFS", "DFS", "Dijkstra's", "Prim's"]
        self.selected_algorithm = tk.StringVar()
        self.algorithm_combobox = ttk.Combobox(self.master, textvariable=self.selected_algorithm, values=self.algorithm_options)
        self.algorithm_combobox.pack()

        self.run_algo_button = tk.Button(self.master, text="Run Algorithm", command=self.run_algorithm)
        self.run_algo_button.pack()

        self.restart_button = tk.Button(self.master, text="New Graph", command=self.restart_app)
        self.restart_button.pack()

        self.start_vertex_menu = None
        self.play_button = None
        self.pause_button = None
        self.back_button = None
        self.forward_button = None
        self.rewind_button = None
        self.export_button = None

    def run_algorithm(self):
        if hasattr(self, 'queue_text_id'):
            self.canvas.delete(self.queue_text_id)
        if hasattr(self, 'distances_text_id'):
            self.canvas.delete(self.distances_text_id)
        if hasattr(self, 'distance_det_id'):
            for det_id in self.distance_det_id:
                self.canvas.delete(det_id)
        if hasattr(self, 'msg_text_id'):
            self.canvas.delete(self.msg_text_id)
        if hasattr(self, 'stack_text_id'):
            self.canvas.delete(self.stack_text_id)
        if hasattr(self, 'traversal_text_id'):
            self.canvas.delete(self.traversal_text_id)
        if hasattr(self, 'msg_text_id'):
            self.canvas.delete(self.msg_text_id)
        if hasattr(self, 'queue_text_id'):
            self.canvas.delete(self.queue_text_id)
        if hasattr(self, 'traversal_text_id'):
            self.canvas.delete(self.traversal_text_id)
        if hasattr(self, 'msg_text_id'):
            self.canvas.delete(self.msg_text_id)
        for vertex_id, vertex in self.graph.vertices.items():
            self.canvas.itemconfig(vertex.canvas_oval_id, fill='#3ABEF9', outline='black', width=1)
            self.canvas.itemconfig(vertex.canvas_label_id, fill="#FFBF78")
        for start, ends in self.graph.adj_list.items():
            for end, _ in ends:
                self.redraw_edge(start, end)
        algorithm = self.selected_algorithm.get()
        if algorithm == "BFS":
            self.run_bfs()
        elif algorithm == "DFS":
            self.run_dfs()
        elif algorithm == "Dijkstra's":
            self.run_dijkstra()
        elif algorithm == "Prim's":
            self.run_prim()

    def run_bfs(self):
        if self.play_button:
            self.play_button.pack_forget()
        if self.pause_button:
            self.pause_button.pack_forget()
        if self.back_button:
            self.back_button.pack_forget()
        if self.forward_button:
            self.forward_button.pack_forget()
        if self.export_button:
            self.export_button.pack_forget()
        if self.rewind_button:
            self.rewind_button.pack_forget()
        
        self.play_button = tk.Button(self.master, text="Play", command=self.play)
        self.play_button.pack(pady=5)
        self.pause_button = tk.Button(self.master, text="Pause", command=self.pause)
        self.pause_button.pack(pady=5)
        self.back_button = tk.Button(self.master, text="Back", command=self.prev_frame)
        self.back_button.pack(pady=5)
        self.forward_button = tk.Button(self.master, text="Forward", command=self.next_frame)
        self.forward_button.pack(pady=5)
        self.rewind_button = tk.Button(self.master, text="Rewind", command=self.rewind)
        self.rewind_button.pack(pady=5)
        self.export_button = tk.Button(self.master, text="Export to PDF", state=tk.DISABLED, command=lambda: self.export_to_pdf(f"bfs_visualization{datetime.now()}see.pdf"))
        self.export_button.pack(pady=5)

        self.start_bfs()
    
    def run_dfs(self):
        if self.play_button:
            self.play_button.pack_forget()
        if self.pause_button:
            self.pause_button.pack_forget()
        if self.back_button:
            self.back_button.pack_forget()
        if self.forward_button:
            self.forward_button.pack_forget()
        if self.rewind_button:
            self.rewind_button.pack_forget()
        if self.export_button:
            self.export_button.pack_forget()
        
        self.play_button = tk.Button(self.master, text="Play", command=self.play)
        self.play_button.pack(pady=5)
        self.pause_button = tk.Button(self.master, text="Pause", command=self.pause)
        self.pause_button.pack(pady=5)
        self.back_button = tk.Button(self.master, text="Back", command=self.prev_frame)
        self.back_button.pack(pady=5)
        self.forward_button = tk.Button(self.master, text="Forward", command=self.next_frame)
        self.forward_button.pack(pady=5)
        self.rewind_button = tk.Button(self.master, text="Rewind", command=self.rewind)
        self.rewind_button.pack(pady=5)
        self.export_button = tk.Button(self.master, text="Export to PDF", state=tk.DISABLED, command=lambda: self.export_to_pdf(f"dfs_visualization{datetime.now()}.pdf"))
        self.export_button.pack(pady=5)

        self.start_dfs()


    def run_dijkstra(self):
        if not self.graph.is_weighted:
            messagebox.showerror('Error', f"The graph is not weighted")
            return
        start_vertex_label = tk.Label(self.master, text="Start Vertex:")
        start_vertex_label.pack(pady=5)
        self.start_vertex_options = tk.StringVar(self.master)
        self.start_vertex_options.set(list(self.graph.vertices)[0])
        self.start_vertex_menu = tk.OptionMenu(self.master, self.start_vertex_options, *self.graph.vertices)
        self.start_vertex_menu.pack(pady=5)
        if self.play_button:
            self.play_button.pack_forget()
        if self.pause_button:
            self.pause_button.pack_forget()
        if self.back_button:
            self.back_button.pack_forget()
        if self.forward_button:
            self.forward_button.pack_forget()
        if self.rewind_button:
            self.rewind_button.pack_forget()
        if self.export_button:
            self.export_button.pack_forget()
        
        self.play_button = tk.Button(self.master, text="Play", command=self.play)
        self.play_button.pack(pady=5)
        self.pause_button = tk.Button(self.master, text="Pause", command=self.pause)
        self.pause_button.pack(pady=5)
        self.back_button = tk.Button(self.master, text="Back", command=self.prev_frame)
        self.back_button.pack(pady=5)
        self.forward_button = tk.Button(self.master, text="Forward", command=self.next_frame)
        self.forward_button.pack(pady=5)
        self.rewind_button = tk.Button(self.master, text="Rewind", command=self.rewind)
        self.rewind_button.pack(pady=5)
        self.export_button = tk.Button(self.master, text="Export to PDF", state=tk.DISABLED, command=lambda: self.export_to_pdf(f"dijkstra_visualization{datetime.now()}.pdf"))
        self.export_button.pack(pady=5)
        self.start_dijkstra()
        
    def run_prim(self):
        if not self.graph.is_weighted:
            messagebox.showerror('Error', f"The graph is not weighted")
            return
        if self.play_button:
            self.play_button.pack_forget()
        if self.pause_button:
            self.pause_button.pack_forget()
        if self.back_button:
            self.back_button.pack_forget()
        if self.forward_button:
            self.forward_button.pack_forget()
        if self.rewind_button:
            self.rewind_button.pack_forget()
        if self.export_button:
            self.export_button.pack_forget()
        
        self.play_button = tk.Button(self.master, text="Play", command=self.play)
        self.play_button.pack(pady=5)
        self.pause_button = tk.Button(self.master, text="Pause", command=self.pause)
        self.pause_button.pack(pady=5)
        self.back_button = tk.Button(self.master, text="Back", command=self.prev_frame)
        self.back_button.pack(pady=5)
        self.forward_button = tk.Button(self.master, text="Forward", command=self.next_frame)
        self.forward_button.pack(pady=5)
        self.rewind_button = tk.Button(self.master, text="Rewind", command=self.rewind)
        self.rewind_button.pack(pady=5)
        self.export_button = tk.Button(self.master, text="Export to PDF", state=tk.DISABLED, command=lambda: self.export_to_pdf(f"prim_visualization{datetime.now()}.pdf"))
        self.export_button.pack(pady=5)
        self.start_prim()

    def start_bfs(self):
        log = self.graph.bfs()
        self.frames = parse_bfs_log(log)
        self.algo = 'bfs'
        self.current_frame_index = 0
        self.export_button.config(state=tk.NORMAL)

    def start_dfs(self):
        log = self.graph.dfs()
        self.frames = parse_dfs_log(log)
        self.algo = 'dfs'
        self.current_frame_index = 0
        self.export_button.config(state=tk.NORMAL)
    
    def start_dijkstra(self):
        self.algo = 'dijkstra'

    def start_prim(self):
        log = self.graph.prim()
        self.frames = parse_prim_log(log)
        self.algo = 'prim'
        self.current_frame_index = 0
        self.export_button.config(state=tk.NORMAL)

    def play(self):
        if self.algo == 'dijkstra':
            selected_start_vertex = self.start_vertex_options.get()
            log = self.graph.dijkstra(selected_start_vertex)
            self.frames = parse_dijkstra_log(log)
        self.current_frame_index = 0
        self.is_paused = False
        self.export_button.config(state=tk.NORMAL)
        self.animate_frames()

    def pause(self):
        self.is_paused = True

    def animate_frames(self):
        if not self.is_paused and self.current_frame_index < len(self.frames) - 1:
            self.next_frame()
            self.master.after(2000, self.animate_frames)

    def display_frame(self, index):
        if self.algo == 'bfs':
            self.display_bfs_frame(index)
        elif self.algo == 'dfs':
            self.display_dfs_frame(index)
        elif self.algo == 'dijkstra':
            self.display_dijkstra_frame(index)
        elif self.algo == 'prim':
            self.display_prim_frame(index)
    
    def display_dijkstra_frame(self, index):
        if 0 <= index < len(self.frames):
            frame = self.frames[index]

            for vertex_id, vertex in self.graph.vertices.items():
                self.canvas.itemconfig(vertex.canvas_oval_id, fill='#3ABEF9', outline='black', width=1)
                self.canvas.itemconfig(vertex.canvas_label_id, fill="#FFBF78")

            for start, ends in self.graph.adj_list.items():
                for end, _ in ends:
                    self.redraw_edge(start, end)
            parents = frame['parents']
            for child in parents:
                self.redraw_edge(child, parents[child], color='red')

            for vertex_id in frame['visited']:
                vertex = self.graph.get_vertex(vertex_id)
                self.canvas.itemconfig(vertex.canvas_oval_id, fill='green')
                self.canvas.itemconfig(vertex.canvas_label_id, fill='white')

            if frame['active_vertex']:
                active_vertex = self.graph.get_vertex(frame['active_vertex'])
                self.canvas.itemconfig(active_vertex.canvas_oval_id, fill='red')
                self.canvas.itemconfig(active_vertex.canvas_label_id, fill='white')


            for edge in frame['active_edges']:
                self.redraw_edge(edge[0], edge[1], color='blue')

            if frame['current_neighbor']:
                current_neighbor = self.graph.get_vertex(frame['current_neighbor'])
                self.canvas.itemconfig(current_neighbor.canvas_oval_id, outline='orange', width=4)
                self.canvas.itemconfig(current_neighbor.canvas_label_id, fill='black')

            if hasattr(self, 'queue_text_id'):
                self.canvas.delete(self.queue_text_id)
            if hasattr(self, 'distances_text_id'):
                self.canvas.delete(self.distances_text_id)
            if hasattr(self, 'distance_det_id'):
                for det_id in self.distance_det_id:
                    self.canvas.delete(det_id)
            if hasattr(self, 'msg_text_id'):
                self.canvas.delete(self.msg_text_id)

            queue_str = "Priority Queue: " + " -> ".join([f"{item[1]}({item[0]})" for item in frame['queue']])
            self.queue_text_id = self.canvas.create_text(self.algo_x_offset, self.algo_y_offset, anchor=tk.NW, text=queue_str, font=("Helvetica", 22))

            distances_str = "Distances:"
            self.distances_text_id = self.canvas.create_text(self.algo_x_offset, self.algo_y_offset + 100, anchor=tk.NW, text=distances_str, font=("Helvetica", 22))

            vertices = list(frame['distances'].keys())
            distances = list(frame['distances'].values())
            self.distance_det_id = []

            for i, vertex in enumerate(vertices):
                self.distance_det_id.append(self.canvas.create_text(self.algo_x_offset + 150 + i*70, self.algo_y_offset + 100, anchor=tk.NW, text=vertex, font=("Helvetica", 22)))

            for i, distance in enumerate(distances):
                self.distance_det_id.append(self.canvas.create_text(self.algo_x_offset + 150 + i*70, self.algo_y_offset + 130, anchor=tk.NW, text=distance, font=("Helvetica", 22)))


            msg = f"Message: {frame['message']}"
            self.msg_text_id = self.canvas.create_text(self.algo_x_offset, self.algo_y_offset + 180, anchor=tk.NW, text=msg, font=("Helvetica", 22))

            self.current_frame_index = index

    def display_prim_frame(self, index):
        if 0 <= index < len(self.frames):
            frame = self.frames[index]

            for vertex_id, vertex in self.graph.vertices.items():
                self.canvas.itemconfig(vertex.canvas_oval_id, fill='#3ABEF9', outline='black', width=1)
                self.canvas.itemconfig(vertex.canvas_label_id, fill="#FFBF78")

            for start, ends in self.graph.adj_list.items():
                for end, _ in ends:
                    self.redraw_edge(start, end)

            mst_edges = frame['mst_edges']
            for edge in mst_edges:
                self.redraw_edge(edge[0], edge[1], color='red')
            
            for vertex_id in frame['visited']:
                vertex = self.graph.get_vertex(vertex_id)
                self.canvas.itemconfig(vertex.canvas_oval_id, fill='green')
                self.canvas.itemconfig(vertex.canvas_label_id, fill='white')

            if frame['active_vertex']:
                active_vertex = self.graph.get_vertex(frame['active_vertex'])
                self.canvas.itemconfig(active_vertex.canvas_oval_id, fill='red')
                self.canvas.itemconfig(active_vertex.canvas_label_id, fill='white')


            for edge in frame['active_edges']:
                self.redraw_edge(edge[0], edge[1], color='blue')

            if frame['current_neighbor']:
                current_neighbor = self.graph.get_vertex(frame['current_neighbor'])
                self.canvas.itemconfig(current_neighbor.canvas_oval_id, outline='orange', width=4)
                self.canvas.itemconfig(current_neighbor.canvas_label_id, fill='black')

            if hasattr(self, 'queue_text_id'):
                self.canvas.delete(self.queue_text_id)
            if hasattr(self, 'mst_edges_text_id'):
                self.canvas.delete(self.mst_edges_text_id)
            if hasattr(self, 'mst_edges_det_id'):
                for det_id in self.mst_edges_det_id:
                    self.canvas.delete(det_id)
            if hasattr(self, 'msg_text_id'):
                self.canvas.delete(self.msg_text_id)

            queue_str = "Priority Queue: " + " -> ".join([f"{item[1]}-{item[2]}({item[0]})" for item in frame['queue']])
            queue_str = textwrap.fill(queue_str, 60)
            self.queue_text_id = self.canvas.create_text(self.algo_x_offset, self.algo_y_offset, anchor=tk.NW, text=queue_str, font=("Helvetica", 22))

            msg = f"Message: {frame['message']}"
            self.msg_text_id = self.canvas.create_text(self.algo_x_offset, self.algo_y_offset + 250 , anchor=tk.NW, text=msg, font=("Helvetica", 22))

            self.current_frame_index = index

    def display_dfs_frame(self, index):
        if 0 <= index < len(self.frames):
            frame = self.frames[index]

            for vertex_id, vertex in self.graph.vertices.items():
                self.canvas.itemconfig(vertex.canvas_oval_id, fill='#3ABEF9', outline='black', width=1)
                self.canvas.itemconfig(vertex.canvas_label_id, fill="#FFBF78")

            for start, ends in self.graph.adj_list.items():
                for end, _ in ends:
                    self.redraw_edge(start, end)


            for vertex_id in frame['visited']:
                vertex = self.graph.get_vertex(vertex_id)
                self.canvas.itemconfig(vertex.canvas_oval_id, fill='green')
                self.canvas.itemconfig(vertex.canvas_label_id, fill='white')

            if frame['active_vertex']:
                active_vertex = self.graph.get_vertex(frame['active_vertex'])
                self.canvas.itemconfig(active_vertex.canvas_oval_id, fill='red')
                self.canvas.itemconfig(active_vertex.canvas_label_id, fill='white')


            for edge in frame['active_edges']:
                self.redraw_edge(edge[0], edge[1], color='blue')

            if frame['current_neighbor']:
                current_neighbor = self.graph.get_vertex(frame['current_neighbor'])
                self.canvas.itemconfig(current_neighbor.canvas_oval_id, outline='orange', width=4)
                self.canvas.itemconfig(current_neighbor.canvas_label_id, fill='black')

            if hasattr(self, 'stack_text_id'):
                self.canvas.delete(self.stack_text_id)
            if hasattr(self, 'traversal_text_id'):
                self.canvas.delete(self.traversal_text_id)
            if hasattr(self, 'msg_text_id'):
                self.canvas.delete(self.msg_text_id)

            stack_str = "Stack: " + " -> ".join(frame['queue'])
            self.stack_text_id = self.canvas.create_text(self.algo_x_offset, self.algo_y_offset, anchor=tk.NW, text=stack_str, font=("Helvetica", 22))

            traversal_str = "Traversal: " + " -> ".join(frame['traversal'])
            self.traversal_text_id = self.canvas.create_text(self.algo_x_offset, self.algo_y_offset + 50, anchor=tk.NW, text=traversal_str, font=("Helvetica", 22))

            msg = f"Message: {frame['message']}"
            self.msg_text_id = self.canvas.create_text(self.algo_x_offset, self.algo_y_offset + 100, anchor=tk.NW, text=msg, font=("Helvetica", 22))

            self.current_frame_index = index



    def display_bfs_frame(self, index):
        if 0 <= index < len(self.frames):
            frame = self.frames[index]

            for vertex_id, vertex in self.graph.vertices.items():
                self.canvas.itemconfig(vertex.canvas_oval_id, fill='#3ABEF9', outline='black', width=1)
                self.canvas.itemconfig(vertex.canvas_label_id, fill="#FFBF78")

            for start, ends in self.graph.adj_list.items():
                for end, _ in ends:
                    self.redraw_edge(start, end)

            for vertex_id in frame['visited']:
                vertex = self.graph.get_vertex(vertex_id)
                self.canvas.itemconfig(vertex.canvas_oval_id, fill='green')
                self.canvas.itemconfig(vertex.canvas_label_id, fill='white')

            if frame['active_vertex']:
                active_vertex = self.graph.get_vertex(frame['active_vertex'])
                self.canvas.itemconfig(active_vertex.canvas_oval_id, fill='red')
                self.canvas.itemconfig(active_vertex.canvas_label_id, fill='white')


            for edge in frame['active_edges']:
                self.redraw_edge(edge[0], edge[1], color='blue')

            if frame['current_neighbor']:
                current_neighbor = self.graph.get_vertex(frame['current_neighbor'])
                self.canvas.itemconfig(current_neighbor.canvas_oval_id, outline='orange', width=4)
                self.canvas.itemconfig(current_neighbor.canvas_label_id, fill='black')

            if hasattr(self, 'queue_text_id'):
                self.canvas.delete(self.queue_text_id)
            if hasattr(self, 'traversal_text_id'):
                self.canvas.delete(self.traversal_text_id)
            if hasattr(self, 'msg_text_id'):
                self.canvas.delete(self.msg_text_id)

            queue_str = "Queue: " + " -> ".join(frame['queue'])
            self.queue_text_id = self.canvas.create_text(self.algo_x_offset, self.algo_y_offset, anchor=tk.NW, text=queue_str,  font=("Helvetica", 22))

            traversal_str = "Traversal: " + " -> ".join(frame['traversal'])
            self.traversal_text_id = self.canvas.create_text(self.algo_x_offset, self.algo_y_offset + 50, anchor=tk.NW, text=traversal_str,  font=("Helvetica", 22))

            msg = f"Message: {frame['message']}"
            self.msg_text_id = self.canvas.create_text(self.algo_x_offset, self.algo_y_offset + 100, anchor=tk.NW, text=msg,  font=("Helvetica", 22))

            self.current_frame_index = index


    def next_frame(self):
        if self.current_frame_index < len(self.frames) - 1:
            self.display_frame(self.current_frame_index + 1)

    def prev_frame(self):
        if self.current_frame_index > 0:
            self.display_frame(self.current_frame_index - 1)
    
    def rewind(self):
        self.current_frame_index = 0
        self.display_frame(self.current_frame_index)
        self.is_paused = True


    def restart_app(self):
        self.master.destroy()
        self.master = tk.Tk()
        self.__init__(self.master)
