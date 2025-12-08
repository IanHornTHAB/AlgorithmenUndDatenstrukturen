import heapq  # Python's Implementierung einer Priority Queue


def dijkstra_shortest_path(graph, start_node_id, end_node_id):

    # Existrieren Start und Ziel überhaupt? Wenn Start oder Ziel nicht im Netzwerk existieren, bricht die Funktion ab.
    if start_node_id not in graph.nodes or end_node_id not in graph.nodes:
        return None, float('inf')

    # Speichert die bisher geringsten Energiekosten zu jedem Knoten
    distances = {node_id: float('inf') for node_id in graph.nodes} # {} = Directionary --> Map in Java 
    distances[start_node_id] = 0 # der start knoten soll null sein 

    # Speichert den Vorgängerknoten auf dem kürzesten Weg
    previous_nodes = {node_id: None for node_id in graph.nodes}

    # Priority Queue: (Distanz, Knoten-ID)
    pq = [(0, start_node_id)]

    while pq: # solange die quue nicht leer ist machen wir weiter 
        current_distance, current_node_id = heapq.heappop(pq) # heappop ist eine funktion aus der Standardbib "heapq", es nimmt das kleine element aus pq und speichert die 1. und 2. komponente (und das vor dem "=" sind die zwei variabel namen die wir setzen)

        # Wenn wir eine kürzere Distanz bereits gefunden haben, überspringen
        if current_distance > distances[current_node_id]:
            continue

        # Wenn wir am Ziel sind, den Pfad rekonstruieren
        if current_node_id == end_node_id:
            path = []
            while current_node_id is not None:
                path.append(current_node_id) #path ist eine leere liste und wir machen mit append die elemente (als erstes das Ziel z.b "D" dranhängen) in der nächsten runde kommmen dann C usw. dazu
                current_node_id = previous_nodes[current_node_id] # "springe einen Schritt zurück auf den Vorgänger Knoten z.b vor D kam C"
                # wenn du gerade von A nach B gehst:
                # curent_node_id = "A"
                # neighbor_id = "B"
                # previous_nodes["B"] = "A"


            return path[::-1], distances[end_node_id]  # Rückgabe vom umgekehrten Pfad und die Gesamtenergie # Return beendet die ganze Funktion 

        for edge in graph.get_neighbors(current_node_id):
            if edge.restricted:
                continue

            neighbor_id = edge.to_node # Speichere in der Variable neighbor_id, zu welchem Knoten diese Kante führt.
            distance = current_distance + edge.energy

            
            if distance < distances[neighbor_id]: # Wenn ein kürzerer Weg zum Nachbarn gefunden wurde
                distances[neighbor_id] = distance # 1. speichern wir neue Kosten
                previous_nodes[neighbor_id] = current_node_id # 2. merken uns den Vorgänger
                heapq.heappush(pq, (distance, neighbor_id)) # 3. packen den Nachbarn in die Queue

    return None, float('inf')  # Kein Pfad gefunden


# continue -> nächste Runde der aktuellen schleife
# break -> aktuelle schleife beenden
# return -> Funktion komplett beenden 