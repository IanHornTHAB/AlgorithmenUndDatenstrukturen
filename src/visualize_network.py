"""
Kleines Hilfsskript, um das Drohnennetzwerk aus einer JSON-Datei als SVG zu rendern.
Es kommt ohne externe Bibliotheken aus und erzeugt standardmäßig docs/network.svg.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Dict, Iterable, Tuple


def load_network_json(path: Path):
    data = json.loads(path.read_text())
    return data.get("nodes", []), data.get("edges", [])


def compute_positions(nodes: Iterable[dict], radius: float = 200.0, center: Tuple[float, float] = (250.0, 250.0)) -> Dict[str, Tuple[float, float]]:
    nodes = list(nodes)
    total = len(nodes)
    if total == 0:
        return {}

    cx, cy = center
    positions = {}
    for idx, node in enumerate(nodes):
        angle = 2 * math.pi * idx / total - math.pi / 2
        positions[node["id"]] = (cx + radius * math.cos(angle), cy + radius * math.sin(angle))
    return positions


def color_for_type(node_type: str) -> str:
    palette = {
        "distributor": "#2563eb",
        "delivery": "#16a34a",
        "charging": "#f59e0b",
    }
    return palette.get(node_type, "#0f172a")


def build_svg(nodes: Iterable[dict], edges: Iterable[dict], positions: Dict[str, Tuple[float, float]], size: int = 500) -> str:
    elements = []
    elements.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}" '
        'style="background:#f8fafc;font-family:Arial,sans-serif;">'
    )
    elements.append(
        "<defs>"
        '<marker id="arrow" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
        '<path d="M0 0 L10 5 L0 10 z" fill="#334155" />'
        "</marker>"
        "</defs>"
    )

    for edge in edges:
        if edge["from"] not in positions or edge["to"] not in positions:
            continue

        x1, y1 = positions[edge["from"]]
        x2, y2 = positions[edge["to"]]
        marker_start = ' marker-start="url(#arrow)"' if edge.get("bidirectional") else ""
        elements.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="#334155" stroke-width="2.5" marker-end="url(#arrow)"{marker_start} />'
        )

        mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2
        label = f"E:{edge['energy']} C:{edge['capacity']}"
        elements.append(
            f'<text x="{mid_x:.1f}" y="{mid_y - 6:.1f}" fill="#475569" font-size="12" text-anchor="middle">{label}</text>'
        )

    for node in nodes:
        if node["id"] not in positions:
            continue

        x, y = positions[node["id"]]
        color = color_for_type(node["type"])
        elements.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="22" fill="{color}" stroke="#0f172a" stroke-width="2"/>')
        elements.append(
            f'<text x="{x:.1f}" y="{y + 4:.1f}" fill="#f8fafc" font-size="12" font-weight="bold" text-anchor="middle">{node["id"]}</text>'
        )
        elements.append(
            f'<text x="{x:.1f}" y="{y + 28:.1f}" fill="#0f172a" font-size="10" text-anchor="middle">{node["type"]}</text>'
        )

    elements.append("</svg>")
    return "\n".join(elements)


def main():
    repo_root = Path(__file__).resolve().parent.parent
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else repo_root / "data" / "test_network.json"
    output_path = Path(sys.argv[2]) if len(sys.argv) > 2 else repo_root / "docs" / "network.svg"

    nodes, edges = load_network_json(input_path)
    positions = compute_positions(nodes)
    svg = build_svg(nodes, edges, positions)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(svg)
    print(f"SVG gespeichert unter: {output_path}")


if __name__ == "__main__":
    main()


# ============================================================
# NEUE FUNKTION: Visualisierung direkt aus Graph-Objekt
# ============================================================

def visualize_graph_object(graph, output_path: Path = None, auto_open: bool = True):
    """
    Visualisiert ein Graph-Objekt (aus graph.py) als SVG.
    Zeigt auch gesperrte Kanten rot und gestrichelt an.
    
    Parameter:
        graph: Das Graph-Objekt aus eurem Programm
        output_path: Wo die SVG gespeichert werden soll (default: docs/network.svg)
        auto_open: Ob die SVG automatisch im Browser geöffnet werden soll
    """
    import webbrowser
    
    # Standard-Ausgabepfad
    if output_path is None:
        repo_root = Path(__file__).resolve().parent.parent
        output_path = repo_root / "docs" / "network_current.svg"
    
    # Konvertiere Graph-Objekt zu nodes/edges Listen
    nodes = []
    for node in graph.nodes.values():
        nodes.append({
            "id": node.id,
            "type": node.type
        })
    
    edges = []
    seen_edges = set()  # Um Duplikate zu vermeiden
    
    for node_id, edge_list in graph.adj.items():
        for edge in edge_list:
            # Erstelle eindeutigen Key für diese Kante
            edge_key = (edge.from_node, edge.to_node)
            
            # Überspringe, wenn wir diese Kante schon haben
            if edge_key in seen_edges:
                continue
            
            seen_edges.add(edge_key)
            
            edges.append({
                "from": edge.from_node,
                "to": edge.to_node,
                "energy": edge.energy,
                "capacity": edge.capacity,
                "bidirectional": edge.bidirectional,
                "restricted": edge.restricted  # NEU: Sperrzone-Info
            })
    
    # Positionen berechnen
    positions = compute_positions(nodes)
    
    # SVG erstellen (mit Sperrzonen-Support)
    svg = build_svg_with_restrictions(nodes, edges, positions)
    
    # SVG speichern
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(svg)
    
    print(f"\n✓ Visualisierung gespeichert: {output_path}")
    
    # Im Browser öffnen
    if auto_open:
        webbrowser.open(f"file://{output_path.absolute()}")
        print(f"✓ Wird im Browser geöffnet...")


def build_svg_with_restrictions(nodes: Iterable[dict], edges: Iterable[dict], positions: Dict[str, Tuple[float, float]], size: int = 500) -> str:
    """
    Erweiterte SVG-Generierung mit Unterstützung für gesperrte Kanten.
    """
    elements = []
    elements.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}" '
        'style="background:#f8fafc;font-family:Arial,sans-serif;">'
    )
    
    # Marker für normale und gesperrte Pfeile
    elements.append(
        "<defs>"
        '<marker id="arrow" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
        '<path d="M0 0 L10 5 L0 10 z" fill="#334155" />'
        "</marker>"
        '<marker id="arrow-restricted" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
        '<path d="M0 0 L10 5 L0 10 z" fill="#dc2626" />'
        "</marker>"
        "</defs>"
    )

    # Kanten zeichnen
    for edge in edges:
        if edge["from"] not in positions or edge["to"] not in positions:
            continue

        x1, y1 = positions[edge["from"]]
        x2, y2 = positions[edge["to"]]
        
        # Gesperrte Kanten rot und gestrichelt
        is_restricted = edge.get("restricted", False)
        
        if is_restricted:
            stroke_color = "#dc2626"  # Rot
            stroke_dasharray = ' stroke-dasharray="5,5"'
            marker_end = 'url(#arrow-restricted)'
            marker_start = ' marker-start="url(#arrow-restricted)"' if edge.get("bidirectional") else ""
        else:
            stroke_color = "#334155"  # Normal
            stroke_dasharray = ""
            marker_end = 'url(#arrow)'
            marker_start = ' marker-start="url(#arrow)"' if edge.get("bidirectional") else ""
        
        elements.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{stroke_color}" stroke-width="2.5" marker-end="{marker_end}"{marker_start}{stroke_dasharray} />'
        )

        # Label (auch rot bei gesperrten Kanten)
        mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2
        label = f"E:{edge['energy']} C:{edge['capacity']}"
        if is_restricted:
            label += " 🚫"
        
        label_color = "#dc2626" if is_restricted else "#475569"
        elements.append(
            f'<text x="{mid_x:.1f}" y="{mid_y - 6:.1f}" fill="{label_color}" font-size="12" text-anchor="middle">{label}</text>'
        )

    # Knoten zeichnen
    for node in nodes:
        if node["id"] not in positions:
            continue

        x, y = positions[node["id"]]
        color = color_for_type(node["type"])
        elements.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="22" fill="{color}" stroke="#0f172a" stroke-width="2"/>')
        elements.append(
            f'<text x="{x:.1f}" y="{y + 4:.1f}" fill="#f8fafc" font-size="12" font-weight="bold" text-anchor="middle">{node["id"]}</text>'
        )
        elements.append(
            f'<text x="{x:.1f}" y="{y + 28:.1f}" fill="#0f172a" font-size="10" text-anchor="middle">{node["type"]}</text>'
        )

    elements.append("</svg>")
    return "\n".join(elements)