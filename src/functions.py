import json

from graph import Graph, Node, Edge


# ============================================================
# BASISFUNKTIONEN (B1-B3)
# ============================================================

def load_network(filename):
    """B1: Lädt ein Drohnennetzwerk aus einer JSON-Datei."""
    
    try: 
        with open(filename, 'r') as f:
            data = json.load(f)

    except FileNotFoundError:
        print(f"❌ Fehler: Die Datei '{filename}' wurde nicht gefunden.")
        return None
    
    except json.JSONDecodeError:
        print(f"❌ Fehler: Die Datei '{filename}' ist kein gültiges JSON-Format.")
        return None
    
    g = Graph()

    for node_data in data.get('nodes', []):
        node = Node(
            node_id=node_data['id'],
            node_type=node_data['type']
        )
        g.add_node(node)

    for edge_data in data.get('edges', []):
        edge = Edge(
            from_node=edge_data['from'],
            to_node=edge_data['to'],
            energy=edge_data['energy'],
            capacity=edge_data['capacity'],
            bidirectional=edge_data.get('bidirectional', False)
        )
        g.add_edge(edge)

    print(f"✓ Netzwerk erfolgreich aus '{filename}' geladen!")
    print(f"  → {len(g.nodes)} Knoten")
    print(f"  → {sum(len(edges) for edges in g.adj.values())} Kanten")

    return g


def set_restricted(graph, from_node_id, to_node_id, restricted_status=True):
    """B2: Setzt einen Flugkorridor auf gesperrt oder frei."""
    
    for edge in graph.get_neighbors(from_node_id):
        if edge.to_node == to_node_id:
            edge.restricted = restricted_status
                
            status_text = "gesperrt" if restricted_status else "freigegeben"
            print(f"✓ Korridor {from_node_id} → {to_node_id} wurde {status_text}.")

            if edge.bidirectional:
                for reverse_edge in graph.get_neighbors(to_node_id):
                    if reverse_edge.to_node == from_node_id:
                        reverse_edge.restricted = restricted_status
                        print(f"✓ Gegenrichtung {to_node_id} → {from_node_id} wurde auch {status_text}.")
                        break
            return
    
    print(f"❌ Fehler: Kante von {from_node_id} nach {to_node_id} wurde nicht gefunden.")


def add_node_to_network(graph, node_id, node_type):
    """B3: Fügt einen neuen Knoten zum Netzwerk hinzu."""
    
    if node_id in graph.nodes:
        print(f"❌ Fehler: Knoten '{node_id}' existiert bereits.")
        return
    
    new_node = Node(node_id=node_id, node_type=node_type)
    graph.add_node(new_node)
    
    print(f"✓ Knoten '{node_id}' (Typ: {node_type}) wurde hinzugefügt.")


def add_edge_to_network(graph, from_node_id, to_node_id, energy, capacity, bidirectional=False):
    """B3: Fügt eine neue Kante zum Netzwerk hinzu."""
    
    if from_node_id not in graph.nodes:
        print(f"❌ Fehler: Knoten '{from_node_id}' existiert nicht.")
        return

    if to_node_id not in graph.nodes:
        print(f"❌ Fehler: Knoten '{to_node_id}' existiert nicht.")
        return

    new_edge = Edge(
        from_node=from_node_id,
        to_node=to_node_id,
        energy=energy,
        capacity=capacity,
        bidirectional=bidirectional
    )
    graph.add_edge(new_edge)

    richtung = "↔" if bidirectional else "→"
    print(f"✓ Kante {from_node_id} {richtung} {to_node_id} wurde hinzugefügt.")


def update_edge_energy(graph, from_node_id, to_node_id, new_energy):
    """B3: Ändert die Energiekosten einer bestehenden Kante."""
    
    for edge in graph.get_neighbors(from_node_id):
        if edge.to_node == to_node_id:

            old_energy = edge.energy
            edge.energy = new_energy
            print(f"✓ Energie von {from_node_id} → {to_node_id} geändert: {old_energy} → {new_energy}")

            if edge.bidirectional:
                for reverse_edge in graph.get_neighbors(to_node_id):
                    if reverse_edge.to_node == from_node_id:
                        reverse_edge.energy = new_energy
                        break
            return
    
    print(f"❌ Fehler: Kante von {from_node_id} nach {to_node_id} wurde nicht gefunden.")


# ============================================================
# ANALYSEFUNKTIONEN (F1-F6)
# ============================================================

def check_reachability(graph, start_node_id):
    """
    F1: Prüft, welche Knoten von einem Startknoten aus erreichbar sind.
    Verwendet BFS (Breadth-First Search).
    """
    from algorithmsbfs import bfs_reachable
    
    # Validierung
    if start_node_id not in graph.nodes:
        print(f"❌ Fehler: Knoten '{start_node_id}' existiert nicht.")
        return
    
    print(f"\n{'='*50}")
    print(f"ERREICHBARKEITSANALYSE von '{start_node_id}'")
    print(f"{'='*50}\n")
    
    # BFS ausführen
    reachable = bfs_reachable(graph, start_node_id)
    
    # Ergebnisse nach Typ gruppieren
    distributors = []
    charging = []
    delivery = []
    
    for node_id in reachable:
        if node_id == start_node_id:
            continue  # Startknoten überspringen
        
        node = graph.nodes[node_id]
        if node.type == "distributor":
            distributors.append(node_id)
        elif node.type == "charging":
            charging.append(node_id)
        elif node.type == "delivery":
            delivery.append(node_id)
    
    # Ausgabe
    print(f"📍 Startknoten: {start_node_id}")
    print(f"✓ Erreichbare Knoten: {len(reachable) - 1} von {len(graph.nodes) - 1}\n")
    
    if distributors:
        print(f"🏢 Verteilzentren: {', '.join(distributors)}")
    if charging:
        print(f"🔋 Ladestationen: {', '.join(charging)}")
    if delivery:
        print(f"📦 Lieferorte: {', '.join(delivery)}")
    
    # Unerreichbare Knoten
    all_nodes = set(graph.nodes.keys())
    unreachable = all_nodes - reachable
    
    if unreachable:
        print(f"\n❌ NICHT erreichbar: {', '.join(unreachable)}")
        print(f"   → Diese Orte sind vom Netzwerk abgeschnitten!")
    else:
        print(f"\n✓ Alle Knoten sind erreichbar!")
    
    print(f"\n{'='*50}\n")


def find_route(graph, start_node_id, end_node_id):
    """
    F2: Findet die energieeffizienteste Route zwischen zwei Knoten.
    Verwendet Dijkstra-Algorithmus.
    """
    from algorithms import dijkstra_shortest_path
    
    # Validierung
    if start_node_id not in graph.nodes:
        print(f"❌ Fehler: Startknoten '{start_node_id}' existiert nicht.")
        return
    
    if end_node_id not in graph.nodes:
        print(f"❌ Fehler: Zielknoten '{end_node_id}' existiert nicht.")
        return
    
    if start_node_id == end_node_id:
        print(f"❌ Fehler: Start und Ziel sind identisch.")
        return
    
    print(f"\n{'='*50}")
    print(f"ROUTENBERECHNUNG: {start_node_id} → {end_node_id}")
    print(f"{'='*50}\n")
    
    # Dijkstra ausführen
    path, total_energy = dijkstra_shortest_path(graph, start_node_id, end_node_id)
    
    if path is None:
        print(f"❌ KEINE ROUTE GEFUNDEN!")
        print(f"   → {end_node_id} ist von {start_node_id} aus nicht erreichbar.")
        print(f"   → Mögliche Gründe:")
        print(f"      • Gesperrte Korridore blockieren den Weg")
        print(f"      • Knoten ist vom Netzwerk abgeschnitten")
    else:
        print(f"✓ Route gefunden!\n")
        print(f"📍 Start:  {start_node_id}")
        print(f"📍 Ziel:   {end_node_id}\n")
        
        # Route visualisieren
        print(f"🛫 Flugroute:")
        for i in range(len(path) - 1):
            current = path[i]
            next_node = path[i + 1]
            
            # Finde die Kante zwischen current und next
            for edge in graph.get_neighbors(current):
                if edge.to_node == next_node:
                    print(f"   {i+1}. {current} → {next_node}  (Energie: {edge.energy})")
                    break
        
        print(f"\n⚡ Gesamtenergie: {total_energy} Einheiten")
        print(f"🔢 Anzahl Hops:  {len(path) - 1}")
    
    print(f"\n{'='*50}\n")


def analyze_network_resilience(graph):
    """
    F4: Analysiert die Ausfallsicherheit des Netzwerks.
    Findet kritische Verbindungen (Bridges), deren Ausfall das Netzwerk trennt.
    """
    from algorithms import find_bridges
    
    print(f"\n{'='*60}")
    print(f"NETZWERK-RESILIENZ-ANALYSE (F4)")
    print(f"{'='*60}\n")
    
    # Bridges finden
    bridges = find_bridges(graph)
    
    # Ergebnisse anzeigen
    if not bridges:
        print("✓ HERVORRAGEND! Keine kritischen Korridore gefunden.")
        print("  → Das Netzwerk ist robust und ausfallsicher.")
        print("  → Jeder Korridor hat alternative Routen.")
    else:
        print(f"🔴 KRITISCHE KORRIDORE (Bridges): {len(bridges)} gefunden\n")
        print("Diese Flugkorridore sind KRITISCH für die Netzwerk-Konnektivität:")
        print("Ihr Ausfall würde Teile des Netzwerks unerreichbar machen!\n")
        
        for i, (from_node, to_node) in enumerate(bridges, 1):
            # Finde die Kante für zusätzliche Informationen
            edge_info = ""
            for edge in graph.get_neighbors(from_node):
                if edge.to_node == to_node:
                    direction = "↔" if edge.bidirectional else "→"
                    edge_info = f" (Energie: {edge.energy}, Kapazität: {edge.capacity})"
                    break
            
            print(f"   {i}. {from_node} {direction} {to_node}{edge_info}")
            print(f"      ⚠️  Einzige Verbindung - KEINE alternative Route!")
        
        # Empfehlungen
        print(f"\n{'─'*60}")
        print("💡 EMPFEHLUNGEN zur Verbesserung der Ausfallsicherheit:\n")
        print("   1. Füge alternative Routen zu den kritischen Korridoren hinzu")
        print("   2. Erhöhe die Redundanz durch zusätzliche Verbindungen")
        print("   3. Priorisiere Wartung und Überwachung dieser Korridore")
        print("   4. Erstelle Notfallpläne für den Ausfall dieser Verbindungen")
    
    # Statistik
    total_edges = sum(len(edges) for edges in graph.adj.values())
    if total_edges > 0:
        critical_percentage = (len(bridges) / total_edges) * 100
        print(f"\n{'─'*60}")
        print(f"📊 STATISTIK:")
        print(f"   • Gesamtzahl Korridore: {total_edges}")
        print(f"   • Kritische Korridore: {len(bridges)}")
        print(f"   • Kritikalität: {critical_percentage:.1f}%")
        
        if critical_percentage == 0:
            resilience = "AUSGEZEICHNET ✓✓✓"
        elif critical_percentage < 20:
            resilience = "GUT ✓✓"
        elif critical_percentage < 50:
            resilience = "MITTEL ✓"
        else:
            resilience = "NIEDRIG ⚠️"
        
        print(f"   • Resilienz-Bewertung: {resilience}")
    
    print(f"\n{'='*60}\n")
    
    return bridges