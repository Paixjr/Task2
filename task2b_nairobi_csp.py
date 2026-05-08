# Sub-counties (17):
#   1. Westlands        2. Dagoretti North   3. Dagoretti South
#   4. Langata          5. Kibra             6. Roysambu
#   7. Kasarani         8. Ruaraka           9. Embakasi North
#  10. Embakasi West   11. Embakasi Central 12. Embakasi South
#  13. Embakasi East   14. Makadara         15. Kamukunji
#  16. Starehe         17. Mathare

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
# 1. Sub-county adjacency (based on Nairobi political map)
SUB_COUNTIES = [
    "Westlands", "Dagoretti_N", "Dagoretti_S", "Langata", "Kibra",
    "Roysambu",  "Kasarani",   "Ruaraka",     "Embakasi_N", "Embakasi_W",
    "Embakasi_C","Embakasi_S", "Embakasi_E",  "Makadara",  "Kamukunji",
    "Starehe",   "Mathare",
]

FULL_NAMES = {
    "Westlands":  "Westlands",
    "Dagoretti_N":"Dagoretti North",
    "Dagoretti_S":"Dagoretti South",
    "Langata":    "Langata",
    "Kibra":      "Kibra",
    "Roysambu":   "Roysambu",
    "Kasarani":   "Kasarani",
    "Ruaraka":    "Ruaraka",
    "Embakasi_N": "Embakasi North",
    "Embakasi_W": "Embakasi West",
    "Embakasi_C": "Embakasi Central",
    "Embakasi_S": "Embakasi South",
    "Embakasi_E": "Embakasi East",
    "Makadara":   "Makadara",
    "Kamukunji":  "Kamukunji",
    "Starehe":    "Starehe",
    "Mathare":    "Mathare",
}

# Adjacency list – derived from official Nairobi sub-county boundaries
NEIGHBOURS = {
    "Westlands":   ["Roysambu", "Kasarani", "Dagoretti_N", "Starehe", "Kamukunji"],
    "Dagoretti_N": ["Westlands", "Dagoretti_S", "Kibra", "Starehe"],
    "Dagoretti_S": ["Dagoretti_N", "Kibra", "Langata"],
    "Langata":     ["Dagoretti_S", "Kibra", "Embakasi_S", "Embakasi_W"],
    "Kibra":       ["Dagoretti_N", "Dagoretti_S", "Langata", "Embakasi_W", "Makadara", "Kamukunji"],
    "Roysambu":    ["Westlands", "Kasarani", "Mathare", "Starehe"],
    "Kasarani":    ["Westlands", "Roysambu", "Ruaraka", "Mathare", "Embakasi_N"],
    "Ruaraka":     ["Kasarani", "Embakasi_N", "Mathare"],
    "Embakasi_N":  ["Kasarani", "Ruaraka", "Embakasi_C", "Embakasi_E", "Makadara"],
    "Embakasi_W":  ["Langata", "Kibra", "Embakasi_C", "Embakasi_S"],
    "Embakasi_C":  ["Embakasi_N", "Embakasi_W", "Embakasi_S", "Embakasi_E", "Makadara"],
    "Embakasi_S":  ["Langata", "Embakasi_W", "Embakasi_C", "Embakasi_E"],
    "Embakasi_E":  ["Embakasi_N", "Embakasi_C", "Embakasi_S", "Makadara"],
    "Makadara":    ["Kibra", "Embakasi_N", "Embakasi_C", "Embakasi_E", "Kamukunji"],
    "Kamukunji":   ["Westlands", "Dagoretti_N", "Kibra", "Makadara", "Starehe"],
    "Starehe":     ["Westlands", "Dagoretti_N", "Roysambu", "Kamukunji", "Mathare"],
    "Mathare":     ["Roysambu", "Kasarani", "Ruaraka", "Starehe"],
}
# 2. CSP Solver – try increasing number of colours until solution found
def is_consistent(region, colour, assignment, neighbours):
    for nb in neighbours[region]:
        if nb in assignment and assignment[nb] == colour:
            return False
    return True


def select_unassigned(assignment, regions, neighbours, colours):
    """MRV heuristic: pick region with fewest remaining legal colours."""
    unassigned = [r for r in regions if r not in assignment]
    def mrv(r):
        return sum(1 for c in colours if is_consistent(r, c, assignment, neighbours))
    return min(unassigned, key=mrv)


def backtrack(assignment, regions, neighbours, colours, calls):
    calls[0] += 1
    if len(assignment) == len(regions):
        return assignment
    region = select_unassigned(assignment, regions, neighbours, colours)
    for colour in colours:
        if is_consistent(region, colour, assignment, neighbours):
            assignment[region] = colour
            result = backtrack(assignment, regions, neighbours, colours, calls)
            if result is not None:
                return result
            del assignment[region]
    return None


def solve_with_k_colours(k):
    """Try to find a valid colouring with exactly k colours."""
    palette = [f"C{i}" for i in range(k)]
    calls   = [0]
    sol     = backtrack({}, SUB_COUNTIES, NEIGHBOURS, palette, calls)
    return sol, calls[0]


print("=" * 60)
print("TASK 2(b): Nairobi Sub-County Map Colouring – CSP Solver")
print("=" * 60)

solution    = None
num_colours = 0
for k in range(2, 6):
    print(f"\nTrying {k} colours …", end=" ")
    sol, calls = solve_with_k_colours(k)
    if sol:
        solution    = sol
        num_colours = k
        print(f"SUCCESS (after {calls} recursive calls)")
        break
    else:
        print("No solution.")

if solution:
    # Map generic colour names to display names
    COLOUR_LABELS = {
        "C0": "Blue",  "C1": "Red",
        "C2": "Green", "C3": "Yellow", "C4": "Purple",
    }
    DISPLAY_COLOURS = {
        "Blue":   "#2980B9",
        "Red":    "#C0392B",
        "Green":  "#27AE60",
        "Yellow": "#F39C12",
        "Purple": "#8E44AD",
    }

    named_solution = {r: COLOUR_LABELS[c] for r, c in solution.items()}

    print(f"\nMinimum colours required: {num_colours}")
    print(f"\n{'Sub-County':<18}  {'Full Name':<22}  Colour")
    print("-" * 55)
    for sc in SUB_COUNTIES:
        print(f"{sc:<18}  {FULL_NAMES[sc]:<22}  {named_solution[sc]}")

    # Verify constraints
    print("\nConstraint Verification:")
    all_ok = True
    for sc in SUB_COUNTIES:
        for nb in NEIGHBOURS[sc]:
            if named_solution[sc] == named_solution[nb]:
                print(f"  VIOLATION: {sc} – {nb}")
                all_ok = False
    if all_ok:
        print("  All adjacency constraints satisfied! ✓")

# 3. Visualise – schematic node-link diagram of Nairobi sub-counties

# Approximate schematic (x, y) positions for a readable layout
POSITIONS = {
    "Westlands":   (2.5, 7.0),
    "Roysambu":    (4.0, 8.0),
    "Kasarani":    (5.5, 8.0),
    "Ruaraka":     (6.5, 7.0),
    "Mathare":     (4.5, 6.5),
    "Starehe":     (3.0, 5.8),
    "Kamukunji":   (2.0, 5.0),
    "Dagoretti_N": (1.5, 6.0),
    "Dagoretti_S": (1.0, 5.0),
    "Kibra":       (1.5, 4.0),
    "Langata":     (1.0, 3.0),
    "Makadara":    (4.5, 4.5),
    "Embakasi_N":  (6.0, 5.5),
    "Embakasi_W":  (2.5, 3.0),
    "Embakasi_C":  (4.5, 3.5),
    "Embakasi_E":  (6.0, 3.5),
    "Embakasi_S":  (3.5, 2.0),
}

fig, ax = plt.subplots(figsize=(12, 10))
ax.set_xlim(0, 8); ax.set_ylim(1, 9.5)
ax.axis("off")
ax.set_title(
    f"Nairobi Sub-Counties Map Colouring – CSP Solution\n"
    f"Minimum colours used: {num_colours}  |  No adjacent sub-counties share a colour",
    fontsize=13, fontweight="bold", pad=12,
)

# Draw edges
drawn = set()
for sc, nbs in NEIGHBOURS.items():
    x1, y1 = POSITIONS[sc]
    for nb in nbs:
        edge = tuple(sorted([sc, nb]))
        if edge not in drawn:
            x2, y2 = POSITIONS[nb]
            ax.plot([x1, x2], [y1, y2], "-", color="#AAAAAA",
                    linewidth=1.2, alpha=0.6, zorder=1)
            drawn.add(edge)

# Draw nodes
RADIUS = 0.38
for sc, (cx, cy) in POSITIONS.items():
    col_name  = named_solution[sc]
    hex_col   = DISPLAY_COLOURS[col_name]
    circle = plt.Circle((cx, cy), RADIUS, color=hex_col,
                         ec="black", linewidth=1.5, zorder=2)
    ax.add_patch(circle)
    # Abbreviation inside circle
    abbr = sc.replace("Embakasi_", "Emb\n").replace("Dagoretti_", "Dag\n")
    ax.text(cx, cy, abbr, ha="center", va="center",
            fontsize=6.5, fontweight="bold", color="white", zorder=3)
    # Full name below
    ax.text(cx, cy - RADIUS - 0.12, FULL_NAMES[sc],
            ha="center", va="top", fontsize=5.5, color="#333333", zorder=3)

# Legend
used_colours = sorted(set(named_solution.values()))
patches = [mpatches.Patch(color=DISPLAY_COLOURS[c], label=c) for c in used_colours]
ax.legend(handles=patches, loc="lower right", fontsize=10,
          title=f"Colours ({num_colours} total)", title_fontsize=10)

plt.tight_layout()
plt.savefig("nairobi_map_colouring.png", dpi=150, bbox_inches="tight")
plt.show()
print("\n[Saved] nairobi_map_colouring.png")
print("\nTask 2(b) Complete!")
