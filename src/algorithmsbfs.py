from collections import deque

def bfs_reachable(graph, start_node_id):
    """
    Prüft mit BFS, welche Knoten von einem Startknoten aus erreichbar sind. 
    """
    # Überprüfung, ob der Startknoten überhaupt im Graphen existiert
    if start_node_id not in graph.nodes:
        return set()  # Leeres Set, wenn der Startknoten nicht existiert

    visited = set()  # Ein Set, um besuchte Knoten zu speichern
    queue = deque([start_node_id])  # Eine Queue für die zu besuchenden Knoten
    visited.add(start_node_id)

    while queue:
        current_node_id = queue.popleft()  # Nimm den ersten Knoten aus der Queue

        # Gehe durch alle Nachbarn des aktuellen Knotens
        for edge in graph.get_neighbors(current_node_id):
            
            # Ignoriere gesperrte Korridore
            if edge.restricted:
                continue
            
            neighbor_id = edge.to_node
            
            if neighbor_id not in visited:
                visited.add(neighbor_id)
                queue.append(neighbor_id)

    return visited  # Gibt das Set aller besuchten (erreichbaren) Knoten zurück
