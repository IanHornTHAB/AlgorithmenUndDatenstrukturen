import heapq  # Python's Implementierung einer Priority Queue
from collections import deque


# ============================================================
# ALGORITHMUS 1: Dijkstra's Shortest Path (F2)
# ZWECK: Findet den energieeffizientesten Pfad zwischen zwei Knoten
# KOMPLEXITÄT: O((V + E) log V) mit Priority Queue
# ============================================================

def dijkstra_shortest_path(graph, start_node_id, end_node_id):
    """
    Findet den kürzesten Pfad zwischen zwei Knoten mit Dijkstra's Algorithmus.
    
    Verwendet eine Priority Queue, um immer den Knoten mit den geringsten
    Kosten als nächstes zu bearbeiten (Greedy-Strategie).
    
    PARAMETER:
        graph: Das Graphen-Objekt
        start_node_id (str): ID des Startknotens
        end_node_id (str): ID des Zielknotens
    
    RÜCKGABE:
        tuple: (path, distance) - Liste der Knoten-IDs im Pfad und Gesamtkosten
               oder (None, inf) wenn kein Pfad existiert
    
    KOMPLEXITÄT: O((V + E) log V)
    """
    # Prüfe, ob Start und Ziel existieren
    if start_node_id not in graph.nodes or end_node_id not in graph.nodes:
        return None, float('inf')

    # Initialisierung
    distances = {node_id: float('inf') for node_id in graph.nodes}
    distances[start_node_id] = 0
    previous_nodes = {node_id: None for node_id in graph.nodes}
    
    # Priority Queue: (Distanz, Knoten-ID)
    pq = [(0, start_node_id)]

    while pq:
        current_distance, current_node_id = heapq.heappop(pq)

        # Überspringe, wenn bereits ein besserer Pfad gefunden wurde
        if current_distance > distances[current_node_id]:
            continue

        # Ziel erreicht: Rekonstruiere Pfad
        if current_node_id == end_node_id:
            path = []
            while current_node_id is not None:
                path.append(current_node_id)
                current_node_id = previous_nodes[current_node_id]
            return path[::-1], distances[end_node_id]

        # Betrachte alle Nachbarn
        for edge in graph.get_neighbors(current_node_id):
            if edge.restricted:
                continue

            neighbor_id = edge.to_node
            distance = current_distance + edge.energy

            # Relaxation: Kürzerer Weg gefunden?
            if distance < distances[neighbor_id]:
                distances[neighbor_id] = distance
                previous_nodes[neighbor_id] = current_node_id
                heapq.heappush(pq, (distance, neighbor_id))

    return None, float('inf')  # Kein Pfad gefunden


# ============================================================
# ALGORITHMUS 2: BFS (Breadth-First Search) (F1)
# ZWECK: Prüft, welche Knoten von einem Startknoten erreichbar sind
# KOMPLEXITÄT: O(V + E)
# ============================================================

def bfs_reachable(graph, start_node_id):
    """
    Prüft mit BFS, welche Knoten von einem Startknoten aus erreichbar sind.
    
    BFS durchläuft den Graphen ebenenweise: Erst alle direkten Nachbarn,
    dann alle Nachbarn der Nachbarn, usw.
    
    PARAMETER:
        graph: Das Graphen-Objekt
        start_node_id (str): ID des Startknotens
    
    RÜCKGABE:
        set: Menge aller erreichbaren Knoten-IDs
    
    KOMPLEXITÄT: O(V + E)
    """
    if start_node_id not in graph.nodes:
        return set()

    visited = set()
    queue = deque([start_node_id])
    visited.add(start_node_id)

    while queue:
        current_node_id = queue.popleft()

        for edge in graph.get_neighbors(current_node_id):
            if edge.restricted:
                continue
            
            neighbor_id = edge.to_node
            
            if neighbor_id not in visited:
                visited.add(neighbor_id)
                queue.append(neighbor_id)

    return visited


# ============================================================
# ALGORITHMUS 3: Tarjan's Bridge-Finding Algorithm (F4)
# ZWECK: Findet alle kritischen Kanten (Bridges) im Netzwerk
# KOMPLEXITÄT: O(V + E)
# ============================================================

def find_bridges(graph):
    """
    Findet alle Bridges (kritische Kanten) im Graphen mit Tarjan's Algorithmus.
    
    Eine Bridge ist eine Kante, deren Entfernung das Netzwerk in zwei getrennte
    Teile zerlegt. Basiert auf DFS mit zwei Zeitstempeln pro Knoten:
    - tin[v]: Entdeckungszeit (wann wurde v besucht?)
    - low[v]: Früheste erreichbare Zeit von v aus
    
    Bridge-Bedingung: Eine Kante (v → to) ist eine Bridge, wenn low[to] > tin[v]
    (d.h. es gibt keinen alternativen Weg zurück zu v).
    
    PARAMETER:
        graph: Das Graphen-Objekt
    
    RÜCKGABE:
        list: Liste von Tupeln (from_node, to_node) der kritischen Kanten
    
    KOMPLEXITÄT: O(V + E)
    """
    # Initialisierung
    visited = {node_id: False for node_id in graph.nodes}
    tin = {node_id: -1 for node_id in graph.nodes}  # Entdeckungszeit
    low = {node_id: -1 for node_id in graph.nodes}  # Niedrigste erreichbare Zeit
    timer = [0]
    bridges = []
    
    def dfs(v, parent=None):
        """DFS-Hilfsfunktion zur Bridge-Erkennung."""
        # Markiere Knoten als besucht und setze Zeitstempel
        visited[v] = True
        tin[v] = low[v] = timer[0]
        timer[0] += 1
        
        parent_skipped = False
        
        for edge in graph.get_neighbors(v):
            if edge.restricted:
                continue
            
            to = edge.to_node
            
            # Überspringe Parent bei bidirektionalen Kanten
            if to == parent and not parent_skipped:
                parent_skipped = True
                continue
            
            if visited[to]:
                # Back-Edge: Aktualisiere low[v]
                low[v] = min(low[v], tin[to])
            else:
                # Tree-Edge: Rekursiver Abstieg
                dfs(to, v)
                low[v] = min(low[v], low[to])
                
                # Bridge-Bedingung: low[to] > tin[v]
                if low[to] > tin[v]:
                    bridges.append((v, to))
    
    # Starte DFS von jedem unbesuchten Knoten
    for node_id in graph.nodes:
        if not visited[node_id]:
            dfs(node_id)
    
    return bridges