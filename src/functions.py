import json

from src.graph import Graph, Node, Edge

def load_network(filename):
    
    try: 
        with open(filename, 'r') as f:
            data = json.load(f)

    except FileNotFoundError:
        print(f"Fehler: Die Datei '{filename}' wurde nicht gefunden.")
        return None
    
    except json.JSONDecodeError:
        print(f"Fehler: Die Datei '{filename}' ist kein gültiges JSON-Format")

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
            bidirecional=edge_data.get('bidirectional', False)
        )
        g.add_edge(edge)

        print(f"Netzwerk erfolgreich aus '{filename}' geladen.")
        print(f" - {len(g.nodes)} Knoten")
        print(f" - {sum(len(edges) for edges in g.adj.values())} Kanten")

        return g