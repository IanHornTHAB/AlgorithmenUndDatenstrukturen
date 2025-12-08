# ============================================================
# DATEI: src/graph.py
# ZWECK: Datenstrukturen für das Drohnennetzwerk
# AUTOR: Person 1 (Graph-Architekt)
# ============================================================

# ============================================================
# KLASSE 1: Node (Knoten)
# ZWECK: Repräsentiert einen Ort im Drohnennetzwerk
# ============================================================

class Node:
    """
    Ein Knoten im Drohnennetzwerk.
    
    ATTRIBUTE:
        id (str): Eindeutige Kennung des Knotens (z.B. "HUB", "A1")
        type (str): Typ des Knotens ("distributor", "charging", "delivery")
    """
    
    # --- KONSTRUKTOR ---
    # __init__ ist die spezielle Methode, die beim Erstellen eines Objekts aufgerufen wird
    # self: Referenz auf das Objekt selbst (wie 'this' in Java)
    def __init__(self, node_id, node_type):
        """
        Erstellt einen neuen Knoten.
        
        PARAMETER:
            node_id (str): Die ID des Knotens
            node_type (str): Der Typ des Knotens
        """
        # self.id: Ein Attribut des Objekts (gespeichert im Objekt)
        # = node_id: Der Wert, der beim Erstellen übergeben wurde
        self.id = node_id
        self.type = node_type
    
    # --- STRING-REPRÄSENTATION ---
    # __repr__ ist eine spezielle Methode für die String-Darstellung
    # Wird aufgerufen, wenn man print(node) macht
    def __repr__(self):
        """Gibt eine lesbare Darstellung des Knotens zurück."""
        # f"...": F-String, fügt Variablen ein
        return f"Node(id={self.id}, type={self.type})"


# ============================================================
# KLASSE 2: Edge (Kante)
# ZWECK: Repräsentiert einen Flugkorridor zwischen zwei Knoten
# ============================================================

class Edge:
    """
    Eine Kante (Flugkorridor) im Drohnennetzwerk.
    
    ATTRIBUTE:
        from_node (str): ID des Start-Knotens
        to_node (str): ID des Ziel-Knotens
        energy (int): Energiekosten für diesen Flug
        capacity (int): Maximale Anzahl Drohnen gleichzeitig
        bidirectional (bool): Kann in beide Richtungen geflogen werden?
        restricted (bool): Ist der Korridor gesperrt?
    """
    
    def __init__(self, from_node, to_node, energy, capacity, bidirectional=False):
        """
        Erstellt eine neue Kante.
        
        PARAMETER:
            from_node (str): Start-Knoten
            to_node (str): Ziel-Knoten
            energy (int): Energiekosten
            capacity (int): Kapazität
            bidirectional (bool): Bidirektional? (Default: False)
        """
        self.from_node = from_node
        self.to_node = to_node
        self.energy = energy
        self.capacity = capacity
        self.bidirectional = bidirectional
        # restricted wird standardmäßig auf False gesetzt (nicht gesperrt)
        # Kann später mit set_restricted() geändert werden
        self.restricted = False
    
    def __repr__(self):
        """Gibt eine lesbare Darstellung der Kante zurück."""
        # Wähle das passende Pfeil-Symbol
        arrow = "↔" if self.bidirectional else "→"
        # Zeige an, ob die Kante gesperrt ist
        status = " [GESPERRT]" if self.restricted else ""
        return f"Edge({self.from_node} {arrow} {self.to_node}, E={self.energy}, C={self.capacity}{status})"


# ============================================================
# KLASSE 3: Graph
# ZWECK: Repräsentiert das gesamte Drohnennetzwerk
# ============================================================

class Graph:
    """
    Das gesamte Drohnennetzwerk als Graph.
    
    DATENSTRUKTUR: Adjazenzliste
    - Jeder Knoten hat eine Liste seiner ausgehenden Kanten
    - Effizient für das Durchlaufen von Nachbarn
    
    ATTRIBUTE:
        nodes (dict): Dictionary {node_id: Node-Objekt}
        adj (dict): Dictionary {node_id: [Liste von Edge-Objekten]}
    """
    
    def __init__(self):
        """Erstellt einen leeren Graphen."""
        # nodes: Speichert alle Knoten
        # Key = node_id (String), Value = Node-Objekt
        self.nodes = {}
        
        # adj: Adjazenzliste (speichert alle Kanten)
        # Key = node_id (String), Value = Liste von Edge-Objekten
        # "adj" steht für "adjacency" (Nachbarschaft)
        self.adj = {}
    
    # --- METHODE: Knoten hinzufügen ---
    def add_node(self, node):
        """
        Fügt einen Knoten zum Graphen hinzu.
        
        PARAMETER:
            node (Node): Das Node-Objekt, das hinzugefügt werden soll
        """
        # Prüfe, ob der Knoten bereits existiert
        # 'in' prüft, ob ein Schlüssel im Dictionary existiert
        if node.id not in self.nodes:
            # Füge den Knoten zum nodes-Dictionary hinzu
            self.nodes[node.id] = node
            # Erstelle eine leere Liste für die ausgehenden Kanten
            self.adj[node.id] = []
    
    # --- METHODE: Kante hinzufügen ---
    def add_edge(self, edge):
        """
        Fügt eine Kante zum Graphen hinzu.
        
        PARAMETER:
            edge (Edge): Das Edge-Objekt, das hinzugefügt werden soll
        """
        # Füge die Kante zur Adjazenzliste des Start-Knotens hinzu
        # self.adj[edge.from_node] ist eine Liste
        # .append() fügt ein Element am Ende der Liste hinzu
        self.adj[edge.from_node].append(edge)
        
        # Wenn die Kante bidirektional ist, erstelle auch eine Kante
        # in die Gegenrichtung
        if edge.bidirectional:
            # Erstelle eine neue Edge in die Gegenrichtung
            reverse_edge = Edge(
                from_node=edge.to_node,      # Ziel wird zum Start
                to_node=edge.from_node,      # Start wird zum Ziel
                energy=edge.energy,          # Gleiche Energie
                capacity=edge.capacity,      # Gleiche Kapazität
                bidirectional=True           # Auch bidirektional
            )
            # Füge die Gegenkante hinzu
            self.adj[edge.to_node].append(reverse_edge)
    
    # --- METHODE: Nachbarn eines Knotens abrufen ---
    def get_neighbors(self, node_id):
        """
        Gibt alle ausgehenden Kanten eines Knotens zurück.
        
        PARAMETER:
            node_id (str): Die ID des Knotens
        
        RÜCKGABE:
            list: Liste von Edge-Objekten (kann leer sein)
        """
        # .get(key, default): Sichere Art, auf Dictionary zuzugreifen
        # Wenn node_id existiert, gib die Liste zurück
        # Wenn node_id NICHT existiert, gib [] (leere Liste) zurück
        return self.adj.get(node_id, [])
    
    # --- METHODE: String-Repräsentation ---
    def __str__(self):
        """
        Gibt eine lesbare Darstellung des Graphen zurück.
        Wird aufgerufen bei: print(graph)
        """
        # Erstelle eine mehrzeilige Ausgabe
        output = "=== DROHNENNETZWERK ===\n\n"
        
        # Zeige alle Knoten
        output += "KNOTEN:\n"
        # .values() gibt alle Werte (Node-Objekte) aus dem Dictionary zurück
        for node in self.nodes.values():
            output += f"  - {node}\n"
        
        output += "\nKANTEN:\n"
        # Zeige alle Kanten
        # .items() gibt Paare (key, value) zurück
        for node_id, edges in self.adj.items():
            # Wenn dieser Knoten Kanten hat
            if edges:
                for edge in edges:
                    output += f"  - {edge}\n"
        
        return output
