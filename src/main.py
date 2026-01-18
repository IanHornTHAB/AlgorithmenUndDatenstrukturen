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
    calculate_delivery_capacity,
    analyze_network_resilience,
    calculate_communication_network,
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
    print("  4  │ Lieferkapazität berechnen (F3)")
    print("  5  │ Ausfallsicherheit analysieren (F4)")
    print("  6  │ Kommunikationsnetz berechnen (F6)")
    print()
    print("🔧 NETZWERK MODIFIZIEREN")
    print("  7  │ Sperrzone einrichten (B2)")
    print("  8  │ Sperrzone aufheben (B2)")
    print("  9  │ Knoten hinzufügen (B3)")
    print(" 10  │ Kante hinzufügen (B3)")
    print(" 11  │ Energiekosten ändern (B3)")
    print()
    print("🚪 PROGRAMM")
    print("  0  │ Beenden")
    print()
    print("-"*60)


class CancelOperation(Exception):
    """Exception zum Abbrechen einer Operation und Rückkehr ins Hauptmenü."""
    pass


def show_available_nodes(network):
    """
    Zeigt alle verfügbaren Knoten im Netzwerk an.
    Hilfsfunktion für Knoten-Eingaben.
    """
    print("\n   Verfügbare Knoten:")
    
    # Gruppiere nach Typ
    distributors = []
    charging = []
    delivery = []
    
    for node in network.nodes.values():
        if node.type == "distributor":
            distributors.append(node.id)
        elif node.type == "charging":
            charging.append(node.id)
        elif node.type == "delivery":
            delivery.append(node.id)
    
    # Zeige gruppiert an
    if distributors:
        print(f"   🏭 Verteilzentren: {', '.join(distributors)}")
    if charging:
        print(f"   🔋 Ladestationen:   {', '.join(charging)}")
    if delivery:
        print(f"   📦 Lieferorte:      {', '.join(delivery)}")
    print()


def get_valid_input(prompt, allow_empty=False, allow_cancel=True):
    """
    Hilfsfunktion für Eingabe-Validierung.
    Stellt sicher, dass der Nutzer etwas eingibt.
    
    PARAMETER:
        prompt (str): Der Eingabe-Prompt
        allow_empty (bool): Erlaubt leere Eingaben
        allow_cancel (bool): Erlaubt Abbruch mit Enter bei leerer Eingabe
    
    RÜCKGABE:
        str: Die Benutzereingabe
    
    EXCEPTION:
        CancelOperation: Wird geworfen, wenn der User abbricht
    """
    while True:
        user_input = input(prompt).strip()
        
        # Wenn Eingabe nicht leer ist, gib sie zurück
        if user_input:
            return user_input
        
        # Wenn leere Eingabe erlaubt ist, gib sie zurück
        if allow_empty:
            return user_input
        
        # Wenn Abbruch erlaubt ist, frage den User
        if allow_cancel:
            print("\n💡 Leere Eingabe erkannt.")
            cancel = input("   Zurück zum Hauptmenü? (j/n): ").lower().strip()
            if cancel in ['j', 'ja', 'y', 'yes', '']:
                raise CancelOperation()
            print("   Okay, bitte erneut eingeben.\n")
        else:
            print("❌ Eingabe darf nicht leer sein. Bitte erneut eingeben.")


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
    
    input("\n⏎ Drücke Enter zum Fortfahren...")


def handle_check_reachability(network):
    """Option 2: Erreichbarkeit prüfen (F1)"""
    print("\n📍 Von welchem Knoten aus prüfen?")
    show_available_nodes(network)
    start = get_valid_input("   Knoten-ID (z.B. HUB): ").upper()
    check_reachability(network, start)
    input("\n⏎ Drücke Enter zum Fortfahren...")


def handle_find_route(network):
    """Option 3: Route berechnen (F2)"""
    print("\n🛫 Routenberechnung")
    show_available_nodes(network)
    start = get_valid_input("   Startknoten (z.B. HUB): ").upper()
    end = get_valid_input("   Zielknoten (z.B. A1): ").upper()
    find_route(network, start, end)
    input("\n⏎ Drücke Enter zum Fortfahren...")


def handle_calculate_delivery_capacity(network):
    """Option 4: Lieferkapazität berechnen (F3)"""
    print("\n📦 Lieferkapazität berechnen")
    show_available_nodes(network)
    
    # Start (Verteilzentrum)
    source = get_valid_input("   Verteilzentrum (z.B. HUB): ").upper()
    
    # Zielgebiet (mehrere Lieferorte)
    print("\n   Zielgebiet (mehrere Lieferorte, getrennt durch Komma):")
    targets_input = get_valid_input("   Lieferorte (z.B. A1, A2): ").upper()
    targets = [t.strip() for t in targets_input.split(',')]
    
    calculate_delivery_capacity(network, source, targets)
    input("\n⏎ Drücke Enter zum Fortfahren...")


def handle_analyze_resilience(network):
    """Option 5: Ausfallsicherheit analysieren (F4)"""
    analyze_network_resilience(network)
    input("\n⏎ Drücke Enter zum Fortfahren...")



def handle_calculate_communication_network(network):
    """Option 6: Kommunikationsnetz berechnen (F6)"""
    calculate_communication_network(network)
    input("\n⏎ Drücke Enter zum Fortfahren...")


def handle_set_restricted(network):
    """Option 7: Sperrzone einrichten (B2)"""
    print("\n🚫 Sperrzone einrichten")
    show_available_nodes(network)
    from_node = get_valid_input("   Von Knoten (z.B. HUB): ").upper()
    to_node = get_valid_input("   Zu Knoten (z.B. A1): ").upper()
    set_restricted(network, from_node, to_node, restricted_status=True)
    input("\n⏎ Drücke Enter zum Fortfahren...")


def handle_remove_restricted(network):
    """Option 8: Sperrzone aufheben (B2)"""
    print("\n✅ Sperrzone aufheben")
    
    # Finde alle gesperrten Korridore (jede Richtung einzeln!)
    restricted_corridors = []
    
    for node_id in network.nodes:
        for edge in network.get_neighbors(node_id):
            if edge.restricted:
                # Jede Richtung einzeln zählen!
                restricted_corridors.append((edge.from_node, edge.to_node, edge.energy))
    
    if not restricted_corridors:
        print("\nℹ️  Es gibt aktuell keine gesperrten Korridore.")
        input("\n⏎ Drücke Enter zum Fortfahren...")
        return
    
    print("\n🚫 Gesperrte Korridore:")
    for i, (from_node, to_node, energy) in enumerate(restricted_corridors, 1):
        print(f"   {i}. {from_node} → {to_node}  (Energie: {energy})")
    
    print("\n   Welche Korridore möchtest du freigeben?")
    print("   (Mehrere Nummern mit Komma trennen, z.B. 1, 2, 3)")
    try:
        choices_input = get_valid_input("   Nummern eingeben: ")
        choices = [int(x.strip()) for x in choices_input.replace(',', ' ').split()]
        
        if not choices:
            print("\n❌ Keine Nummern eingegeben!")
        else:
            freed_count = 0
            for choice in choices:
                if 1 <= choice <= len(restricted_corridors):
                    from_node, to_node, _ = restricted_corridors[choice - 1]
                    set_restricted(network, from_node, to_node, restricted_status=False)
                    freed_count += 1
                else:
                    print(f"\n⚠️  Nummer {choice} ist ungültig (muss zwischen 1 und {len(restricted_corridors)} sein).")
            
            if freed_count > 0:
                print(f"\n✓ {freed_count} Korridor(e) erfolgreich freigegeben!")
    except ValueError:
        print("\n❌ Ungültige Eingabe! Bitte gib Nummern ein (z.B. 1, 2, 3).")
    
    input("\n⏎ Drücke Enter zum Fortfahren...")


def handle_add_node(network):
    """Option 9: Knoten hinzufügen (B3)"""
    print("\n➡️ Neuen Knoten hinzufügen")
    node_id = get_valid_input("   Knoten-ID (z.B. CHARGE2): ").upper()
    
    # Frühe Validierung: Prüfe, ob Knoten bereits existiert
    if node_id in network.nodes:
        print(f"\n❌ Fehler: Knoten '{node_id}' existiert bereits.")
        input("\n⏎ Drücke Enter zum Fortfahren...")
        return
    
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
    
    input("\n⏎ Drücke Enter zum Fortfahren...")


def handle_add_edge(network):
    """Option 10: Kante hinzufügen (B3)"""
    print("\n➕ Neue Kante hinzufügen")
    show_available_nodes(network)
    from_node = get_valid_input("   Von Knoten (z.B. HUB): ").upper()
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
    input("\n⏎ Drücke Enter zum Fortfahren...")


def handle_update_energy(network):
    """Option 11: Energiekosten ändern (B3)"""
    print("\n⚡ Energiekosten ändern")
    show_available_nodes(network)
    from_node = get_valid_input("   Von Knoten (z.B. HUB): ").upper()
    to_node = get_valid_input("   Zu Knoten (z.B. A1): ").upper()
    
    try:
        new_energy = int(get_valid_input("   Neue Energiekosten: "))
        update_edge_energy(network, from_node, to_node, new_energy)
    except ValueError:
        print("❌ Ungültige Eingabe. Bitte eine Zahl eingeben.")
    
    input("\n⏎ Drücke Enter zum Fortfahren...")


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
        choice = get_valid_input("➜ Deine Wahl: ", allow_cancel=False)
        
        try:
            # Menü-Optionen
            if choice == "1":
                handle_show_network(network)
            
            elif choice == "2":
                handle_check_reachability(network)
            
            elif choice == "3":
                handle_find_route(network)
            
            elif choice == "4":
                handle_calculate_delivery_capacity(network)
            
            elif choice == "5":
                handle_analyze_resilience(network)

            elif choice == "6":
                handle_calculate_communication_network(network)
            
            elif choice == "7":
                handle_set_restricted(network)
            
            elif choice == "8":
                handle_remove_restricted(network)
            
            elif choice == "9":
                handle_add_node(network)
            
            elif choice == "10":
                handle_add_edge(network)

            elif choice == "11":
                handle_update_energy(network)

            elif choice == "0":
                print("\n" + "="*60)
                print("👋 Programm wird beendet. Auf Wiedersehen!")
                print("="*60 + "\n")
                break
            
            else:
                print("\n❌ Ungültige Eingabe. Bitte wähle eine Option aus dem Menü.")
        
        except CancelOperation:
            print("\n↩️  Zurück zum Hauptmenü...")
            continue


if __name__ == "__main__":
    main()