class Node:
    """Ein Knoten im Drohnennetzwerk (hat eine id und einen type als attribute)."""
    def __init__(self, node_id, node_type):
        self.id = node_id
        self.type = node_type
    
    # repr ist eine Methode für die String-Darstellung
    def __repr__(self):
        """Gibt eine lesbare Darstellung des Knotens zurück."""
        return f"Node(id={self.id}, type={self.type})"

class Edge:
    """Eine Kante (Flugkorridor) im Drohnennetzwerk."""
    
    def __init__(self, from_node, to_node, energy, capacity, bidirectional=False):
        """Erstellt eine neue Kante."""

        self.from_node = from_node
        self.to_node = to_node
        self.energy = energy
        self.capacity = capacity
        self.bidirectional = bidirectional
        # restricted wird standardmäßig auf False gesetzt (nicht gesperrt) kann später mit set_restricted() geändert werden
        self.restricted = False
    
    def __repr__(self):
        """Gibt eine lesbare Darstellung der Kante zurück."""
        arrow = "↔" if self.bidirectional else "→"
        # zeigt ob die Kante gesperrt ist
        status = " [GESPERRT]" if self.restricted else ""
        return f"Edge({self.from_node} {arrow} {self.to_node}, E={self.energy}, C={self.capacity}{status})"

class Graph:
    """ Das gesamte Drohnennetzwerk als Graph.
    wir werden eine Adjazenzliste als unsere Datenstruktur
    unsere Attribute:
        nodes (dict): Dictionary {node_id: Node-Objekt}
        adj (dict): Dictionary {node_id: [Liste von Edge-Objekten]}"""
    
    
    def __init__(self):
        """Erstellt einen leeren Graphen."""
        self.nodes = {}
        
        # Key = node_id (String), Value = Liste von Edge-Objekten
        # "adj" steht für "adjacency" (Nachbarschaft)
        self.adj = {}
    
    def add_node(self, node):
        """Fügt einen Knoten zum Graphen hinzu."""
        if node.id not in self.nodes:
            # Füge den Knoten zum nodes-Dictionary hinzu
            self.nodes[node.id] = node
            # Erstelle eine leere Liste für die ausgehenden Kanten
            self.adj[node.id] = []
    
    def add_edge(self, edge):
        """Fügt eine Kante zum Graphen hinzu."""
        # fügt ein element zur liste hinzu
        self.adj[edge.from_node].append(edge)
        
        if edge.bidirectional:
            # Erstelle eine neue kante in die Gegenrichtung
            reverse_edge = Edge(
                from_node=edge.to_node,      # Ziel wird zum Start
                to_node=edge.from_node,      # Start wird zum Ziel
                energy=edge.energy,          # Gleiche Energie
                capacity=edge.capacity,      # Gleiche Kapazität
                bidirectional=True           # Auch bidirektional
            )
            # Füge die Gegenkante hinzu
            self.adj[edge.to_node].append(reverse_edge)
    
    def get_neighbors(self, node_id):
        """Gibt alle ausgehenden Kanten eines Knotens zurück."""
        # wenn node_id nicht existiert gibt es eine leere liste zurück
        return self.adj.get(node_id, [])

    def __str__(self):
        """
        Gibt eine lesbare Darstellung des Graphen zurück.
        Wird aufgerufen bei: print(graph)
        """
        output = "=== DROHNENNETZWERK ===\n\n"
        
        # --- KNOTEN ---
        output += "📍 KNOTEN (" + str(len(self.nodes)) + " insgesamt)\n"
        output += "─" * 60 + "\n"
        
        # Sortiere Knoten: erst distributor, dann charging, dann delivery
        type_order = {"distributor": 0, "charging": 1, "delivery": 2}
        sorted_nodes = sorted(self.nodes.values(), 
                            key=lambda n: (type_order.get(n.type, 3), n.id))
        
        for node in sorted_nodes:
            # Wähle Icon basierend auf Typ
            if node.type == "distributor":
                icon = "🏭"
                type_name = "Verteilzentrum"
            elif node.type == "charging":
                icon = "🔋"
                type_name = "Ladestation"
            elif node.type == "delivery":
                icon = "📦"
                type_name = "Lieferort"
            else:
                icon = "❓"
                type_name = node.type
            
            # Zähle ausgehende Verbindungen
            num_connections = len(self.adj.get(node.id, []))
            
            # Formatiere die Zeile mit festen Spaltenbreiten
            output += f"  {icon} {node.id:<8} │ Typ: {type_name:<16} │ Verbindungen: {num_connections}\n"
        
        output += "\n🛫 FLUGKORRIDORE\n"
        output += "─" * 60 + "\n"
        
        # Sammle alle Kanten (ohne Duplikate bei bidirektionalen), wenn später eine gegenrichtung auftauch und es wird wieder die andere richtung erzeugt --> schon im set --> nicht nochmal hinzufügen
        seen_edges = set()
        edge_groups = []  
        
        for node_id in sorted(self.nodes.keys()):
            for edge in self.adj.get(node_id, []):
                # Erstelle eindeutigen Schlüssel für bidirektionale Kanten
                edge_key = tuple(sorted([node_id, edge.to_node]))
                
                if edge_key not in seen_edges:
                    seen_edges.add(edge_key)
                    
                    # sammelt beide Richtungen dieser Kante
                    directions = []
                    
                    # Richtung 1: from_node -> to_node
                    for e in self.adj.get(node_id, []):
                        if e.to_node == edge.to_node:
                            directions.append((node_id, edge.to_node, e))
                            break
                    
                    # Richtung 2: to_node -> from_node (falls bidirektional)
                    if edge.bidirectional:
                        for e in self.adj.get(edge.to_node, []):
                            if e.to_node == node_id:
                                directions.append((edge.to_node, node_id, e))
                                break
                    
                    edge_groups.append((node_id, edge.to_node, edge.bidirectional, directions))
        
        # Zeige alle Kanten gruppiert
        # enumerate läuft über die liste und startet bei 1, die ausgabe wird dann automatisch nummeriert   
        for i, (from_node, to_node, is_bidirectional, directions) in enumerate(edge_groups, 1):
            arrow = "↔" if is_bidirectional else "→"
            output += f"\n{i}. {from_node} {arrow} {to_node}\n"
            
            # Zeige die Korridore dieser Kante
            for dir_from, dir_to, edge_obj in directions:
                status = "🚫 GESPERRT" if edge_obj.restricted else "✅ Aktiv"
                output += f"   • {dir_from} → {dir_to}:  "
                output += f"Energie: {edge_obj.energy}, "
                output += f"Kapazität: {edge_obj.capacity}, "
                output += f"Status: {status}\n"
        
        output += "\n" + "─" * 60 + "\n"
        output += "📊 STATISTIK\n"
        
        # Zähle Kanten und Korridore
        total_edges = len(edge_groups)
        total_corridors = 0
        active_corridors = 0
        restricted_corridors = 0
        
        for node_id in self.nodes:
            for edge in self.adj.get(node_id, []):
                total_corridors += 1
                if edge.restricted:
                    restricted_corridors += 1
                else:
                    active_corridors += 1
        
        output += f"   • Kanten: {total_edges} insgesamt\n"
        output += f"   • Korridore: {total_corridors} insgesamt ({active_corridors} aktiv, {restricted_corridors} gesperrt)\n"
        
        return output