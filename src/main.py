from src.functions import (
    load_network,
    set_restricted,
    add_node_to_network,
    add_edge_to_network,
    update_edge_energy,
)
if __name__ == "__main__":

    print("=== Drohnen-Planungstool - Test ===\n")

# -----------------------------------------------------------------------------


    print("Test 1: Netzwerk laden")
    print("-" * 40)

    network = load_network('data/test_network.json')

    if network is None: 
        print("Laden fehlgeschlagen. Programm wird beendet.")
        exit()

    print()

# -----------------------------------------------------------------------------

    print("Test 2: Netzwerk anzeigen")
    print("-" * 40)
    print(network)
    print()

# -----------------------------------------------------------------------------


    print("Test 3: Sperrzone einrichten")
    print("-" * 40)

    set_restricted (network, "HUB", "A2", restricted_status=True)
    print()
    
# -----------------------------------------------------------------------------


    print("Test 4: Neuen Knoten hinzufügen")
    print("-" * 40)

    add_node_to_network(network, "CHARGE2", "charging")
    print()

# -----------------------------------------------------------------------------


    print("Test 5: Neue Kante hinzufügen")
    print("-" * 40)

    add_edge_to_network(network, "A1", "CHARGE2", energy=7, capacity=2, bidirectional=True)
    print()

# -----------------------------------------------------------------------------


    print("Test 6: Energiekosten ändern")
    print("-" * 40)

    update_edge_energy(network, "HUB", "CHARGE", new_energy=8)
    print()

# -----------------------------------------------------------------------------


    print("Test 7: Netzwerk nach allen Änderungen anzeigen")
    print("-" * 40)
    print(network)
    
    print("\n=== Testende ===")