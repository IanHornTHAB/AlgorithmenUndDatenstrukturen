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
    """B2: Setzt einen Flugkorridor auf gesperrt oder frei.
    
    Wichtig: Sperrt nur die angegebene Richtung, nicht automatisch die Gegenrichtung!
    """
    
    for edge in graph.get_neighbors(from_node_id):
        if edge.to_node == to_node_id:
            # Prüfe, ob bereits gesperrt (nur bei Sperrung)
            if restricted_status and edge.restricted:
                print(f"⚠️  Korridor {from_node_id} → {to_node_id} ist bereits gesperrt.")
                return
            
            edge.restricted = restricted_status
                
            status_text = "gesperrt" if restricted_status else "freigegeben"
            print(f"✓ Korridor {from_node_id} → {to_node_id} wurde {status_text}.")
            return
    
    print(f"❌ Fehler: Korridor {from_node_id} → {to_node_id} wurde nicht gefunden.")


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
    from algorithms import bfs_reachable
    
    # Validierung
    if start_node_id not in graph.nodes:
        print(f"❌ Fehler: Knoten '{start_node_id}' existiert nicht.")
        return
    
    start_node = graph.nodes[start_node_id]
    if start_node.type != "distributor":
        print(f"❌ Fehler: '{start_node_id}' ist kein Verteilzentrum.")
        print(f"   Typ: {start_node.type}")
        print(f"   Nur Verteilzentren (distributor) können als Startpunkt verwendet werden.")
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
    
    start_node = graph.nodes[start_node_id]
    if start_node.type != "distributor":
        print(f"❌ Fehler: '{start_node_id}' ist kein Verteilzentrum.")
        print(f"   Typ: {start_node.type}")
        print(f"   Nur Verteilzentren (distributor) können als Startpunkt verwendet werden.")
        return
    
    end_node = graph.nodes[end_node_id]
    if end_node.type != "delivery":
        print(f"❌ Fehler: '{end_node_id}' ist kein Lieferort.")
        print(f"   Typ: {end_node.type}")
        print(f"   Nur Lieferorte (delivery) können als Ziel verwendet werden.")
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
    from algorithms import find_bridges, find_connected_components
    
    print(f"\n{'='*60}")
    print(f"NETZWERK-RESILIENZ-ANALYSE (F4)")
    print(f"{'='*60}\n")
    
    # Finde zusammenhängende Komponenten
    components = find_connected_components(graph)
    
    # Warnung bei getrennten Netzwerkteilen
    if len(components) > 1:
        print(f"⚠️  WARNUNG: Netzwerk besteht aus {len(components)} getrennten Teilen!")
        for i, component in enumerate(components, 1):
            nodes_list = ', '.join(sorted(component))
            print(f"   Teil {i}: {nodes_list} ({len(component)} Knoten)")
        print()
    
    # Bridges finden
    bridges = find_bridges(graph)
    
    # Zähle Kanten und Korridore
    total_corridors = 0
    active_corridors = 0
    restricted_corridors = 0
    
    # Zähle bidirektionale Kanten nur einmal
    counted_edges = set()
    total_edges = 0
    active_edges = 0
    restricted_edges = 0
    
    for node_id in graph.nodes:
        for edge in graph.get_neighbors(node_id):
            # Zähle Korridore (jede Richtung einzeln)
            total_corridors += 1
            if edge.restricted:
                restricted_corridors += 1
            else:
                active_corridors += 1
            
            # Zähle Kanten (bidirektionale nur einmal)
            edge_pair = tuple(sorted([node_id, edge.to_node]))
            if edge_pair not in counted_edges:
                counted_edges.add(edge_pair)
                total_edges += 1
                if edge.restricted:
                    restricted_edges += 1
                else:
                    active_edges += 1
    
    # Gruppiere Bridges nach Komponenten
    if len(components) > 1:
        # Finde heraus, zu welcher Komponente jede Bridge gehört
        bridges_by_component = [[] for _ in components]
        for bridge in bridges:
            from_node, to_node = bridge
            for i, component in enumerate(components):
                if from_node in component:
                    bridges_by_component[i].append(bridge)
                    break
    
    # Ergebnisse anzeigen
    if not bridges:
        print("✓ HERVORRAGEND! Keine kritischen Korridore gefunden.")
        print("  → Das Netzwerk ist robust und ausfallsicher.")
        print("  → Jeder Korridor hat alternative Routen.")
    else:
        # Zähle kritische Kanten und Korridore korrekt
        critical_edges_set = set()
        critical_corridors = 0
        
        for from_node, to_node in bridges:
            # Zähle Kanten (nur einmal pro Paar)
            edge_pair = tuple(sorted([from_node, to_node]))
            critical_edges_set.add(edge_pair)
            
            # Zähle Korridore (beide Richtungen bei bidirektionalen Kanten)
            for edge in graph.get_neighbors(from_node):
                if edge.to_node == to_node:
                    if edge.bidirectional:
                        critical_corridors += 2  # Beide Richtungen sind kritisch
                    else:
                        critical_corridors += 1  # Nur eine Richtung
                    break
        
        critical_edges = len(critical_edges_set)
        
        print(f"🔴 KRITISCHE KORRIDORE (Bridges): {critical_corridors} insgesamt gefunden\n")
        
        if len(components) > 1:
            # Zeige Bridges gruppiert nach Komponenten
            for i, component_bridges in enumerate(bridges_by_component, 1):
                if component_bridges:
                    print(f"Teil {i}:")
                    for j, (from_node, to_node) in enumerate(component_bridges, 1):
                        # Finde die Kante für zusätzliche Informationen
                        for edge in graph.get_neighbors(from_node):
                            if edge.to_node == to_node:
                                direction = "↔" if edge.bidirectional else "→"
                                print(f"   {j}. {from_node} {direction} {to_node} (Energie: {edge.energy}, Kapazität: {edge.capacity})")
                                print(f"      ⚠️  Einzige Verbindung - KEINE alternative Route!")
                                break
                    print()
        else:
            # Zeige alle Bridges
            print("Diese Flugkorridore sind KRITISCH für die Netzwerk-Konnektivität:")
            print("Ihr Ausfall würde Teile des Netzwerks unerreichbar machen!\n")
            
            for i, (from_node, to_node) in enumerate(bridges, 1):
                # Finde die Kante für zusätzliche Informationen
                for edge in graph.get_neighbors(from_node):
                    if edge.to_node == to_node:
                        direction = "↔" if edge.bidirectional else "→"
                        print(f"   {i}. {from_node} {direction} {to_node} (Energie: {edge.energy}, Kapazität: {edge.capacity})")
                        print(f"      ⚠️  Einzige Verbindung - KEINE alternative Route!")
                        break
        
    
    # Sackgassen-Analyse
    from algorithms import find_dead_ends
    
    # Finde alle Verteilzentren (Hubs)
    hubs = [node_id for node_id, node in graph.nodes.items() if node.type == "distributor"]
    
    if hubs:
        all_dead_ends = {}
        for hub_id in hubs:
            dead_ends = find_dead_ends(graph, hub_id)
            if dead_ends:
                all_dead_ends[hub_id] = dead_ends
        
        if all_dead_ends:
            print(f"\n{'─'*60}")
            print("⚠️  SACKGASSEN GEFUNDEN:\n")
            print("Die folgenden Knoten sind vom Hub erreichbar, aber")
            print("Drohnen können von dort NICHT zurück zum Hub fliegen!\n")
            
            for hub_id, dead_ends in all_dead_ends.items():
                print(f"Von {hub_id} aus:")
                for node_id in dead_ends:
                    node = graph.nodes[node_id]
                    print(f"   • {node_id} ({node.type}) - keine Rückkehr möglich")
                print()
            
            print("💡 EMPFEHLUNG:")
            print("   Füge Rückrouten hinzu, damit Drohnen nicht in Sackgassen")
            print("   festhangen. Prüfe die Korridore auf Einbahnstraßen!")
    
    # Statistik
    if active_corridors > 0:
        critical_percentage = (critical_corridors / active_corridors) * 100
        
        print(f"\n{'─'*60}")
        print(f"📊 STATISTIK:")
        print(f"   • Netzwerkteile: {len(components)}")
        print(f"   • Kanten: {total_edges} insgesamt ({active_edges} aktiv, {restricted_edges} gesperrt)")
        print(f"   • Korridore: {total_corridors} insgesamt ({active_corridors} aktiv, {restricted_corridors} gesperrt)")
        print(f"   • Kritische Korridore: {critical_corridors} (entspricht {critical_edges} Kanten)")
        print(f"   • Kritikalität: {critical_percentage:.1f}%")
        
        # Bewertung
        if len(components) > 1:
            # Netzwerk ist getrennt → Automatisch KRITISCH
            if critical_percentage == 0:
                individual_rating = "AUSGEZEICHNET ✓✓✓"
            elif critical_percentage < 20:
                individual_rating = "GUT ✓✓"
            elif critical_percentage < 50:
                individual_rating = "MITTEL ✓"
            else:
                individual_rating = "NIEDRIG ⚠️"
            
            print(f"\n⚠️  GESAMTBEWERTUNG: KRITISCH ⚠️⚠️")
            print(f"    Das Netzwerk ist in {len(components)} Teile getrennt!")
            print(f"    Resilienz der einzelnen Teile: {individual_rating}")
        else:
            # Netzwerk ist zusammenhängend → Normale Bewertung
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


def calculate_communication_network(graph):
    """
    F6: Berechnet ein Kommunikationsnetz mit minimalen Gesamtkosten.
    Nutzt den Minimum Spanning Tree (Kruskal).
    """
    from algorithms import minimum_spanning_network

    print(f"\n{'='*60}")
    print("KOMMUNIKATIONSNETZ (F6)")
    print(f"{'='*60}\n")

    edges, total_cost = minimum_spanning_network(graph)

    if edges is None:
        print("FEHLER: Kein durchgaengiges Netz moeglich.")
        print("Das Netzwerk ist nicht vollstaendig verbunden oder es fehlen nutzbare Kanten.")
        print(f"\n{'='*60}\n")
        return None, float('inf')

    if not edges:
        print("Keine Links notwendig (0 oder 1 Knoten).")
        print(f"\n{'='*60}\n")
        return edges, total_cost

    print("Ausgewaehlte Verbindungen:")
    for idx, (node_a, node_b, cost) in enumerate(edges, 1):
        print(f"  {idx}. {node_a} <-> {node_b} (Kosten: {cost})")

    print(f"\nGesamtkosten: {total_cost}")
    print(f"\n💡 Das Netzwerk besteht aus  ")
    print(f"\n{'='*60}\n")

    return edges, total_cost


# ============================================================
# F3: Lieferkapazität berechnen
# ============================================================

def calculate_delivery_capacity(graph, source_id, target_ids):
    """
    F3: Berechnet die maximale Lieferkapazität von einem Verteilzentrum
    zu einem städtischen Gebiet (mehrere Lieferorte).
    
    Verwendet Ford-Fulkerson Algorithmus (mit BFS = Edmonds-Karp).
    
    PARAMETER:
        graph: Das Graphen-Objekt
        source_id (str): ID des Startknotens (Verteilzentrum)
        target_ids (list): Liste der Zielknoten-IDs (Lieferorte im Gebiet)
    
    RÜCKGABE:
        int: Maximale Anzahl Drohnen, die gleichzeitig geliefert werden können
    """
    from algorithms import ford_fulkerson_max_flow
    
    # Validierung 1: Startknoten existiert
    if source_id not in graph.nodes:
        print(f"❌ Fehler: Startknoten '{source_id}' existiert nicht.")
        return 0
    
    # Validierung 2: Startknoten ist ein Verteilzentrum
    if graph.nodes[source_id].type != "distributor":
        print(f"❌ Fehler: '{source_id}' ist kein Verteilzentrum.")
        print(f"   Typ: {graph.nodes[source_id].type}")
        print(f"   Nur Verteilzentren (distributor) können als Startpunkt verwendet werden.")
        return 0
    
    # Validierung 3: Mindestens ein Zielknoten
    if not target_ids or len(target_ids) == 0:
        print(f"❌ Fehler: Keine Zielknoten angegeben.")
        print(f"   Bitte gib mindestens einen Lieferort an.")
        return 0
    
    # Validierung 4: Alle Zielknoten existieren
    for target_id in target_ids:
        if target_id not in graph.nodes:
            print(f"❌ Fehler: Zielknoten '{target_id}' existiert nicht.")
            return 0
    
    # Validierung 5: Alle Zielknoten sind Lieferorte
    for target_id in target_ids:
        if graph.nodes[target_id].type != "delivery":
            print(f"❌ Fehler: '{target_id}' ist kein Lieferort.")
            print(f"   Typ: {graph.nodes[target_id].type}")
            print(f"   Nur Lieferorte (delivery) können als Ziel verwendet werden.")
            return 0
    
    # Validierung 6: Quelle darf nicht in Zielen enthalten sein
    if source_id in target_ids:
        print(f"❌ Fehler: Startknoten '{source_id}' kann nicht gleichzeitig Zielknoten sein.")
        print(f"   Bitte wähle unterschiedliche Knoten für Start und Ziel.")
        return 0
    
    # Validierung 7: Keine Duplikate in Zielen
    if len(target_ids) != len(set(target_ids)):
        print(f"❌ Fehler: Zielknoten enthalten Duplikate.")
        print(f"   Bitte gib jeden Lieferort nur einmal an.")
        return 0
    
    # Berechne Max-Flow
    max_flow = ford_fulkerson_max_flow(graph, source_id, target_ids)
    
    # Ausgabe
    print(f"\n📊 Lieferkapazität berechnet")
    print(f"{'─' * 60}")
    print(f"   Von: {source_id} ({graph.nodes[source_id].type})")
    print(f"   Zu Gebiet: {', '.join(target_ids)}")
    print(f"\n✓ Maximale Lieferkapazität: {max_flow} Drohnen/Stunde")
    print(f"\n💡 Bedeutung:")
    print(f"   Es können maximal {max_flow} Drohnen gleichzeitig von {source_id}")
    print(f"   zu den Lieferorten im Gebiet fliegen, ohne dass Korridore")
    print(f"   überlastet werden.")
    

    
    return max_flow