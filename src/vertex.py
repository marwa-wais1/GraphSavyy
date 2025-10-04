class Vertex:
    def __init__(self, id):
        self.id = id
        self.x = 0
        self.y = 0
        self.canvas_oval_id = None
        self.canvas_label_id = None

    def set_position(self, x, y):
        self.x = x
        self.y = y

    def get_position(self):
        return self.x, self.y
    