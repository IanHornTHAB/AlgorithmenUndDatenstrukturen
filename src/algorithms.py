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

# ============================================================
# ALGORITHMUS 4: Minimum Spanning Tree (F6)
# ZWECK: Minimiert die Gesamtkosten des Kommunikationsnetzes
# KOMPLEXITAT: O(E log E) mit Kruskal
# ============================================================

def minimum_spanning_network(graph):
    """
    Berechnet ein Kommunikationsnetz mit minimalen Gesamtkosten.

    Verwendet Kruskal's Algorithmus (Union-Find).

    RUECKGABE:
        tuple: (edges, total_cost)
            edges: Liste von Tupeln (node_a, node_b, cost)
            total_cost: Summe der Kosten
        Falls der Graph nicht vollstaendig verbunden ist: (None, inf)

    KOMPLEXITAT: O(E log E)
    """
    if not graph.nodes:
        return [], 0

    # Sammle Kanten ohne Duplikate (bidirektionale nur einmal)
    edge_by_pair = {}
    for node_id in graph.nodes:
        for edge in graph.get_neighbors(node_id):
            if edge.restricted:
                continue

            from_node = edge.from_node
            to_node = edge.to_node
            if from_node == to_node:
                continue

            pair = tuple(sorted([from_node, to_node]))
            cost = edge.energy
            existing = edge_by_pair.get(pair)
            if existing is None or cost < existing[2]:
                edge_by_pair[pair] = (pair[0], pair[1], cost)

    edges = list(edge_by_pair.values())
    edges.sort(key=lambda item: item[2])

    # Union-Find (Disjoint Set Union)
    parent = {node_id: node_id for node_id in graph.nodes}
    rank = {node_id: 0 for node_id in graph.nodes}

    def find(node_id):
        while parent[node_id] != node_id:
            parent[node_id] = parent[parent[node_id]]
            node_id = parent[node_id]
        return node_id

    def union(a, b):
        root_a = find(a)
        root_b = find(b)
        if root_a == root_b:
            return False
        if rank[root_a] < rank[root_b]:
            parent[root_a] = root_b
        elif rank[root_a] > rank[root_b]:
            parent[root_b] = root_a
        else:
            parent[root_b] = root_a
            rank[root_a] += 1
        return True

    selected = []
    total_cost = 0

    for node_a, node_b, cost in edges:
        if union(node_a, node_b):
            selected.append((node_a, node_b, cost))
            total_cost += cost
            if len(selected) == len(graph.nodes) - 1:
                break

    if len(selected) != len(graph.nodes) - 1 and len(graph.nodes) > 1:
        return None, float('inf')

    return selected, total_cost


# ============================================================
# ALGORITHMUS 4: Ford-Fulkerson / Edmonds-Karp (F3)
# ZWECK: Berechnet die maximale Lieferkapazität (Max-Flow)
# KOMPLEXITÄT: O(V * E²) mit BFS
# ============================================================

def ford_fulkerson_max_flow(graph, source_id, sink_ids):
    """
    Berechnet den maximalen Flow von einem Start zu einer oder mehreren Senken.
    
    Verwendet Ford-Fulkerson Algorithmus mit BFS (Edmonds-Karp Variante).
    Findet iterativ erweiternde Pfade im Restgraphen und erhöht den Flow.
    
    PARAMETER:
        graph: Das Graphen-Objekt
        source_id (str): ID des Startknotens (z.B. Verteilzentrum)
        sink_ids (list): Liste der Zielknoten-IDs (z.B. Lieferorte)
    
    RÜCKGABE:
        int: Maximaler Flow (Anzahl Drohnen pro Stunde)
    
    KOMPLEXITÄT: O(V * E²)
    
    ALGORITHMUS (aus Vorlesung):
        1. Initialisiere alle Flows mit 0
        2. Solange ein erweiternder Pfad existiert:
           a. Finde Pfad mit BFS im Restgraphen
           b. Berechne Bottleneck-Kapazität (Minimum auf Pfad)
           c. Erhöhe Flow entlang des Pfads
           d. Aktualisiere Restgraphen
        3. Gebe finalen Flow zurück
    """
    # Erstelle Super-Sink für mehrere Ziele
    SUPER_SINK = "__SUPER_SINK__"
    use_super_sink = len(sink_ids) > 1
    
    if use_super_sink:
        target = SUPER_SINK
    else:
        target = sink_ids[0]
    
    # Initialisiere Residual Graph (Restkapazitäten)
    # residual[u][v] = verbleibende Kapazität von u nach v
    residual = {}
    
    # Baue Residual Graph auf
    for node_id in graph.nodes:
        residual[node_id] = {}
        
        # Forward Edges: Kapazität = c(u,v) - f(u,v), initial f=0
        for edge in graph.get_neighbors(node_id):
            if not edge.restricted:  # Gesperrte Korridore haben Kapazität 0
                residual[node_id][edge.to_node] = edge.capacity
        
        # Backward Edges: Kapazität = f(u,v), initial f=0
        # (werden später hinzugefügt, wenn Flow existiert)
    
    # Super-Sink: Verbinde alle Zielknoten mit unendlicher Kapazität
    if use_super_sink:
        residual[SUPER_SINK] = {}
        for sink_id in sink_ids:
            if sink_id not in residual:
                residual[sink_id] = {}
            residual[sink_id][SUPER_SINK] = float('inf')
    
    def bfs_find_path(source, sink):
        """
        Findet einen erweiternden Pfad von source zu sink mit BFS.
        
        RÜCKGABE:
            list: Pfad als Liste von Knoten-IDs, oder None wenn kein Pfad existiert
        """
        visited = {source}
        queue = deque([source])
        parent = {source: None}
        
        while queue:
            current = queue.popleft()
            
            if current == sink:
                # Pfad gefunden: Rekonstruiere
                path = []
                while current is not None:
                    path.append(current)
                    current = parent[current]
                return path[::-1]  # Umkehren
            
            # Besuche alle Nachbarn mit positiver Restkapazität
            if current in residual:
                for neighbor in residual[current]:
                    if neighbor not in visited and residual[current][neighbor] > 0:
                        visited.add(neighbor)
                        parent[neighbor] = current
                        queue.append(neighbor)
        
        return None  # Kein Pfad gefunden
    
    # Ford-Fulkerson Hauptschleife
    max_flow = 0
    
    while True:
        # Finde erweiternden Pfad mit BFS
        path = bfs_find_path(source_id, target)
        
        if path is None:
            break  # Kein erweiternder Pfad mehr → Fertig!
        
        # Berechne Bottleneck-Kapazität (Minimum auf Pfad)
        bottleneck = float('inf')
        for i in range(len(path) - 1):
            u, v = path[i], path[i + 1]
            bottleneck = min(bottleneck, residual[u][v])
        
        # Erhöhe Flow entlang des Pfads
        for i in range(len(path) - 1):
            u, v = path[i], path[i + 1]
            
            # Forward Edge: Reduziere Restkapazität
            residual[u][v] -= bottleneck
            
            # Backward Edge: Erhöhe Restkapazität (Undo-Möglichkeit)
            if v not in residual:
                residual[v] = {}
            if u not in residual[v]:
                residual[v][u] = 0
            residual[v][u] += bottleneck
        
        # Erhöhe Gesamt-Flow
        max_flow += bottleneck
    
    return max_flow


# ============================================================
# HILFSFUNKTION: Sackgassen-Erkennung (F4)
# ZWECK: Findet Knoten, die vom Hub erreichbar sind, aber keine Rückroute haben
# KOMPLEXITÄT: O(V × (V + E))
# ============================================================

def find_dead_ends(graph, hub_id):
    """
    Findet Sackgassen: Knoten, die vom Hub erreichbar sind,
    aber von denen man nicht zurück zum Hub kommt.
    
    PARAMETER:
        graph: Das Graphen-Objekt
        hub_id (str): ID des Verteilzentrums (Hub)
    
    RÜCKGABE:
        list: Liste der Knoten-IDs, die Sackgassen sind
    
    KOMPLEXITÄT: O(V × (V + E))
        - Für jeden Knoten wird ein BFS durchgeführt
        - BFS hat Komplexität O(V + E)
    """
    # 1. Finde alle vom Hub erreichbaren Knoten
    reachable_from_hub = bfs_reachable(graph, hub_id)
    
    # 2. Prüfe für jeden Knoten, ob Hub von dort erreichbar ist
    dead_ends = []
    for node_id in reachable_from_hub:
        if node_id == hub_id:
            continue
        
        # Prüfe Rückweg: Ist Hub von node_id aus erreichbar?
        reachable_from_node = bfs_reachable(graph, node_id)
        if hub_id not in reachable_from_node:
            dead_ends.append(node_id)
    
    return dead_ends