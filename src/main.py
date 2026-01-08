"""
Drohnen-Planungstool - Interaktives Terminal-Menü
Hauptprogramm für die Verwaltung und Analyse des Drohnennetzwerks
"""

from functions import (
    load_network,
    set_restricted,
    add_node_to_network,
    add_edge_to_network,
    update_edge_energy,
    check_reachability,
    find_route,
)


def print_header():
    """Zeigt den Header des Programms an."""
    print("\n" + "="*60)
    print("     🚁  DROHNEN-PLANUNGSTOOL - NOVA SCHILDA  🚁")
    print("="*60)


def print_menu():
    """Zeigt das Hauptmenü an."""
    print("\n" + "-"*60)
    print("HAUPTMENÜ")
    print("-"*60)
    print()
    print("📊 ANZEIGE & ANALYSE")
    print("  1  │ Netzwerk anzeigen")
    print("  2  │ Erreichbarkeit prüfen (F1)")
    print("  3  │ Effiziente Route berechnen (F2)")
    print()
    print("🔧 NETZWERK MODIFIZIEREN")
    print("  4  │ Sperrzone einrichten (B2)")
    print("  5  │ Sperrzone aufheben")
    print("  6  │ Knoten hinzufügen (B3)")
    print("  7  │ Kante hinzufügen (B3)")
    print("  8  │ Energiekosten ändern (B3)")
    print()
    print("🚪 PROGRAMM")
    print("  0  │ Beenden")
    print()
    print("-"*60)


def get_valid_input(prompt, allow_empty=False):
    """
    Hilfsfunktion für Eingabe-Validierung.
    Stellt sicher, dass der Nutzer etwas eingibt.
    """
    while True:
        user_input = input(prompt).strip()
        if user_input or allow_empty:
            return user_input
        print("❌ Eingabe darf nicht leer sein. Bitte erneut eingeben.")



def show_available_nodes(network, exclude=None):
    for node_id in network.nodes:
        if exclude and node_id == exclude:
            continue 
        print(f"   - {node_id}")



def handle_show_network(network):
    """Option 1: Netzwerk anzeigen"""
    print("\n" + "="*60)
    print("NETZWERK-ÜBERSICHT")
    print("="*60 + "\n")
    print(network)
    
    # Frage, ob Visualisierung gewünscht
    print("\n📊 Möchtest du eine grafische Visualisierung sehen?")
    choice = input("   (j/n): ").lower().strip()
    
    if choice in ['j', 'ja', 'y', 'yes']:
        try:
            from visualize_network import visualize_graph_object
            print("\n🎨 Erstelle Visualisierung...")
            visualize_graph_object(network)
        except Exception as e:
            print(f"\n❌ Fehler bei der Visualisierung: {e}")
            print("   Die Text-Ansicht wurde trotzdem angezeigt.")


def handle_check_reachability(network):
    """Option 2: Erreichbarkeit prüfen (F1)"""
    print("\n📍 Von welchem Knoten aus prüfen?")

    show_available_nodes(network)

    start = get_valid_input("   Knoten-ID (z.B. HUB): ").upper()
    check_reachability(network, start)


def handle_find_route(network):
    """Option 3: Route berechnen (F2)"""
    print("\n🛫 Routenberechnung")
    start = get_valid_input("   Startknoten (z.B. HUB): ").upper()
    end = get_valid_input("   Zielknoten (z.B. A1): ").upper()
    find_route(network, start, end)


def handle_set_restricted(network):
    """Option 4: Sperrzone einrichten (B2)"""
    print("\n🚫 Korridor sperren")
    from_node = get_valid_input("   Von Knoten (z.B. HUB): ").upper()
    to_node = get_valid_input("   Zu Knoten (z.B. A1): ").upper()
    set_restricted(network, from_node, to_node, restricted_status=True)


def handle_unset_restricted(network):
    """Option 5: Sperrzone aufheben"""
    print("\n✅ Korridor freigeben")
    from_node = get_valid_input("   Von Knoten (z.B. HUB): ").upper()
    to_node = get_valid_input("   Zu Knoten (z.B. A1): ").upper()
    set_restricted(network, from_node, to_node, restricted_status=False)


def handle_add_node(network):
    """Option 6: Knoten hinzufügen (B3)"""
    print("\n➕ Neuen Knoten hinzufügen")
    node_id = get_valid_input("   Knoten-ID (z.B. CHARGE2): ").upper()
    
    print("\n   Knotentyp wählen:")
    print("     1 = distributor (Verteilzentrum)")
    print("     2 = charging (Ladestation)")
    print("     3 = delivery (Lieferort)")
    
    type_choice = get_valid_input("   Typ (1-3): ")
    
    type_map = {
        "1": "distributor",
        "2": "charging",
        "3": "delivery"
    }
    
    if type_choice in type_map:
        node_type = type_map[type_choice]
        add_node_to_network(network, node_id, node_type)
    else:
        print("❌ Ungültige Auswahl. Knoten wurde nicht hinzugefügt.")


def handle_add_edge(network):
    """Option 7: Kante hinzufügen (B3)"""
    print("\n➕ Neue Kante hinzufügen")

    show_available_nodes(network)
    from_node = get_valid_input("   Von Knoten (z.B. HUB): ").upper()

    show_available_nodes(network, exclude=from_node)
    to_node = get_valid_input("   Zu Knoten (z.B. A1): ").upper()
    
    try:
        energy = int(get_valid_input("   Energiekosten (z.B. 10): "))
        capacity = int(get_valid_input("   Kapazität (z.B. 3): "))
    except ValueError:
        print("❌ Ungültige Eingabe. Bitte nur Zahlen eingeben.")
        return
    
    bidirectional_input = get_valid_input("   Bidirektional? (j/n): ").lower()
    bidirectional = bidirectional_input == 'j' or bidirectional_input == 'ja'
    
    add_edge_to_network(network, from_node, to_node, energy, capacity, bidirectional)


def handle_update_energy(network):
    """Option 8: Energiekosten ändern (B3)"""
    print("\n⚡ Energiekosten ändern")
    from_node = get_valid_input("   Von Knoten (z.B. HUB): ").upper()
    to_node = get_valid_input("   Zu Knoten (z.B. A1): ").upper()
    
    try:
        new_energy = int(get_valid_input("   Neue Energiekosten: "))
        update_edge_energy(network, from_node, to_node, new_energy)
    except ValueError:
        print("❌ Ungültige Eingabe. Bitte eine Zahl eingeben.")


def main():
    """Hauptfunktion - Einstiegspunkt des Programms"""
    
    print_header()
    
    # Netzwerk laden
    print("\n📂 Lade Netzwerk...")
    network = load_network('data/test_network.json')
    
    if network is None:
        print("\n❌ Programm konnte nicht gestartet werden.")
        print("   Bitte stelle sicher, dass 'data/test_network.json' existiert.")
        return
    
    print("\n✓ Netzwerk erfolgreich geladen!")
    print("   Das Planungstool ist einsatzbereit.\n")
    
    # Hauptschleife
    while True:
        print_menu()
        choice = get_valid_input("➤ Deine Wahl: ")
        
        # Menü-Optionen
        if choice == "1":
            handle_show_network(network)
        
        elif choice == "2":
            handle_check_reachability(network)
        
        elif choice == "3":
            handle_find_route(network)
        
        elif choice == "4":
            handle_set_restricted(network)
        
        elif choice == "5":
            handle_unset_restricted(network)
        
        elif choice == "6":
            handle_add_node(network)
        
        elif choice == "7":
            handle_add_edge(network)
        
        elif choice == "8":
            handle_update_energy(network)
        
        elif choice == "0":
            print("\n" + "="*60)
            print("👋 Programm wird beendet. Auf Wiedersehen!")
            print("="*60 + "\n")
            break
        
        else:
            print("\n❌ Ungültige Eingabe. Bitte wähle eine Option von 0-8.")
        
        # Pause, damit Nutzer Ergebnis sehen kann
        input("\n⏸  Drücke Enter, um fortzufahren...")


if __name__ == "__main__":
    main()
