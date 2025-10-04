# GraphSavyy

# Go to wiki

- video and the description

## Overview

GraphSavyy is a desktop application that allows users to create, visualize, and manipulate graphs. The application supports graph input both interactively and via file upload. Users can visualize graph algorithms like BFS, DFS, Dijkstra's, and Prim's and can export reports of their activities.

## Installation

- Must download tkinter in OS

Follow these steps to set up GraphSavyy:

1. Ensure you have Python installed on your system.
2. Clone the repository and navigate to the project directory
3. create a virtual environment.
    
    ``` python -m venv venv ```

     #### windows

       ``` venv\Scripts\activate ``` 

     #### in linux
       ``` source venv/bin/activate ```

4 install dependencies

``` pip install -r requirements.txt ```

## Usage
Run the application from the project directory:

```bash
python src/main.py
```
### How to Use

- Add Vertices and Edges: Directly through the GUI or by loading from a file.

- Visualize Algorithms: Choose from BFS, DFS, Dijkstra's, or Prim's to see these algorithms in action on the graph.

- Export Reports: Generate reports on your graph and algorithm outcomes if needed.

- Save the graph created if the user clicks on the save button.

- Delete the nodes created, if the uer left click on the node and click on the keyboard the delete key.

- Forward, pause, back to better view the algorithm.