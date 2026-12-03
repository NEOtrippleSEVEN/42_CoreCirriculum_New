# Must Know Concepts for A-Maze-Ing



1. `01_bitwise.md` -- How `cell | 0b001`, `cell & ~0b0010`, checking `cell & 0b0100` work. This is the wall encoding. If this cannot be done fluently, the whole operations become guess work. (similar to `rev_bits` in C )

2. `02_maze_as_graph.md` -- cells = nodes, removed walls = edges, perfect maze = spanning tree. Why "one unique path" and "no loops" are the same thing.

3. `03_recurisve_backtracker` -- The chosen generation algorithm we picked. Write it __*iterativley with an explicit stack*__, not recursion. (Python recursion dieson big mazes)

4. `04_bfs.md` -- Shortest path in unweighted graphs. Qeue , visited set, parent map, path reconstruction. 

5. `05_packaging.md` -- `pyproject.toml`, `python -m build`, wheel vs sdist. You'll be asked to rebuild the package live in a venv during eval.

6. `06_wall_coherence.md` -- Removing walls means updating __two__ cells (my east = neighbor's west). Half the bugs can be found there. 
