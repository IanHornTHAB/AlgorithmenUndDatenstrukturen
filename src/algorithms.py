import heapq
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

    return None, float('inf')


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
# HILFSFUNKTION: Finde alle zusammenhängenden Komponenten
# ZWECK: Erkennt getrennte Netzwerkteile
# KOMPLEXITÄT: O(V + E)
# ============================================================

def find_connected_components(graph):
    """
    Findet alle zusammenhängenden Komponenten im Graphen.
    
    Eine Komponente ist eine Menge von Knoten, die untereinander erreichbar sind,
    aber von anderen Komponenten getrennt sind.
    
    PARAMETER:
        graph: Das Graphen-Objekt
    
    RÜCKGABE:
        list: Liste von Sets, jedes Set enthält die Knoten-IDs einer Komponente
    
    KOMPLEXITÄT: O(V + E)
    """
    visited = set()
    components = []
    
    for node_id in graph.nodes:
        if node_id not in visited:
            # Starte BFS von diesem Knoten
            component = bfs_reachable(graph, node_id)
            components.append(component)
            visited.update(component)
    
    return components


# ============================================================
# ALGORITHMUS 3: Naive Bridge-Finding (F4)
# ZWECK: Findet alle kritischen Kanten (Bridges) im Netzwerk
# KOMPLEXITÄT: O(E × (V + E))
# ============================================================

def find_bridges(graph):
    """
    Findet alle Bridges (kritische Kanten) durch systematisches Testen.
    
    Eine Bridge ist eine Kante, deren Entfernung das Netzwerk in zwei
    getrennte Teile zerlegt.
    
    ANSATZ: Naive Lösung (Brute Force)
    - Teste jede Kante einzeln
    - Entferne sie temporär
    - Prüfe mit BFS, ob Netzwerk noch zusammenhängend ist
    - Wenn nicht → Bridge gefunden!
    
    VORTEILE gegenüber Tarjan:
    - Einfacher zu verstehen (basiert nur auf BFS)
    - Funktioniert perfekt mit gesperrten Kanten
    - Funktioniert perfekt mit bidirektionalen Kanten
    - Robust gegen alle Netzwerkänderungen
    - Funktioniert mit getrennten Netzwerkteilen
    
    NACHTEIL:
    - Langsamer: O(E × (V + E)) statt O(V + E)
    - Aber: Bei Drohnennetzwerken (< 100 Knoten) kein Problem!
    
    PARAMETER:
        graph: Das Graphen-Objekt
    
    RÜCKGABE:
        list: Liste von Tupeln (from_node, to_node) der kritischen Kanten
    
    KOMPLEXITÄT: O(E × (V + E))
    """
    bridges = []
    seen = set()  # Verhindert Duplikate bei bidirektionalen Kanten
    
    # Sammle alle aktiven (nicht gesperrten) Kanten
    all_edges = []
    for node_id in graph.nodes:
        for edge in graph.get_neighbors(node_id):
            if not edge.restricted:
                all_edges.append((node_id, edge.to_node, edge))
    
    # Teste jede Kante einzeln
    for from_node, to_node, edge in all_edges:
        # Sperre Kante temporär
        edge.restricted = True
        
        # Prüfe, ob to_node noch von from_node erreichbar ist
        reachable = bfs_reachable(graph, from_node)
        
        # Wenn to_node nicht mehr erreichbar → Bridge!
        if to_node not in reachable:
            # Normalisiere Paar (alphabetisch sortiert) um Duplikate zu vermeiden
            pair = tuple(sorted([from_node, to_node]))
            if pair not in seen:
                seen.add(pair)
                bridges.append((from_node, to_node))
        
        # Stelle Kante wieder her
        edge.restricted = False
    
    return bridges