class Edge:
    def __init__(self, u, v, weight=None, directed=False):
        self.u = u
        self.v = v
        self.weight = weight
        self.directed = directed
        self.canvas_line_id = None
        self.label_id = None
        self.label_drawn = False