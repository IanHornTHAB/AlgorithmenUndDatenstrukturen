import json

from graph import Graph, Node, Edge




def load_network(filename):
    
    try: 
        with open(filename, 'r') as f:
            data = json.load(f)

    except FileNotFoundError:
        print(f"Fehler: Die Datei '{filename}' wurde nicht gefunden.")
        return None
    
    except json.JSONDecodeError:
        print(f"Fehler: Die Datei '{filename}' ist kein gültiges JSON-Format")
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

    print(f"Netzwerk erfolgreich aus '{filename}' geladen.")
    print(f" - {len(g.nodes)} Knoten")
    print(f" - {sum(len(edges) for edges in g.adj.values())} Kanten")

    return g
    
    


def set_restricted(graph, from_node_id, to_node_id, restricted_status=True):
    for edge in graph.get_neighbors(from_node_id):
        if edge.to_node == to_node_id:
            edge.restricted = restricted_status
                
            status_text = "gesperrt" if restricted_status else "freigegeben"
            print(f"Korridor {from_node_id} -> {to_node_id} wurde {status_text}")

            if edge.bidirectional:
                for reverse_edge in graph.get_neighbors(to_node_id):
                    if reverse_edge.to_node == from_node_id:
                        reverse_edge.restricted = restricted_status
                        print(f"Gegenrichtung {to_node_id} -> {from_node_id} wurde auch {status_text}.")
                        break
            return
    print(f"Kante von {from_node_id} nach {to_node_id} wurde nicht gefunden.")




def add_node_to_network(graph, node_id, node_type):
    """Fügt einen neuen Knoten zum Netzwerk hinzu."""
    
    if node_id in graph.nodes:
        print(f"Fehler: Knoten '{node_id}' existiert bereits.")
        return
    
    new_node = Node(node_id=node_id, node_type=node_type)
    graph.add_node(new_node)
    
    print(f"✓ Knoten '{node_id}' (Typ: {node_type}) wurde hinzugefügt.")



    
def add_edge_to_network(graph, from_node_id, to_node_id, energy, capacity, bidirectional=False):

    if from_node_id not in graph.nodes:
        print(f"Fehler: Knoten '{from_node_id}' existiert nicht.")
        return

    if to_node_id not in graph.nodes:
        print(f"Fehler: Knoten '{to_node_id}' existiert nicht.")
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
    print(f"Kante {from_node_id} {richtung} {to_node_id} wurde hinzugefügt.")



def update_edge_energy(graph, from_node_id, to_node_id, new_energy):

    for edge in graph.get_neighbors(from_node_id):
        if edge.to_node == to_node_id:

            old_energy = edge.energy
            edge.energy = new_energy
            print(f"Energie von {from_node_id} -> {to_node_id} geändert: {old_energy} -> {new_energy}")

            if edge.bidirectional:
                for reverse_edge in graph.get_neighbors(to_node_id):
                    if reverse_edge.to_node == from_node_id:
                        reverse_edge.energy = new_energy
                        break
            return
    print(f"Fehler: Kante von {from_node_id} nach {to_node_id} wurde nicht gefunden.")

    

