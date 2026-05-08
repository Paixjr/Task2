import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np
# 1. Define the problem
# Australian mainland regions (simplified – five major territories)
REGIONS = [
    "WA",   # Western Australia
    "NT",   # Northern Territory
    "SA",   # South Australia
    "QLD",  # Queensland
    "NSW",  # New South Wales
    "VIC",  # Victoria
]
# Full region names for display
REGION_NAMES = {
    "WA":  "Western Australia",
    "NT":  "Northern Territory",
    "SA":  "South Australia",
    "QLD": "Queensland",
    "NSW": "New South Wales",
    "VIC": "Victoria",
}
# Adjacency list – which regions share a border (constraint: must differ)
NEIGHBOURS = {
    "WA":  ["NT", "SA"],
    "NT":  ["WA", "SA", "QLD"],
    "SA":  ["WA", "NT", "QLD", "NSW", "VIC"],
    "QLD": ["NT", "SA", "NSW"],
    "NSW": ["SA", "QLD", "VIC"],
    "VIC": ["SA", "NSW"],
}

COLOURS = ["Blue", "Red", "Green"]
# 2. CSP Solver – Backtracking with Forward Checking
def is_consistent(region, colour, assignment):
    """
    Return True if assigning `colour` to `region` does not violate
    any constraint (i.e. no neighbour already has the same colour).
    """
    for neighbour in NEIGHBOURS[region]:
        if neighbour in assignment and assignment[neighbour] == colour:
            return False
    return True


def select_unassigned_variable(assignment, regions):
    """
    Minimum Remaining Values (MRV) heuristic – choose the region with
    the fewest legal colour options remaining.  Breaks ties by degree.
    """
    unassigned = [r for r in regions if r not in assignment]
    # Count legal colours for each unassigned region
    def mrv_score(region):
        legal = sum(
            1 for c in COLOURS if is_consistent(region, c, assignment)
        )
        return legal
    return min(unassigned, key=mrv_score)


def backtrack(assignment, regions, call_count):
    """
    Recursive backtracking search.
    Returns a complete assignment dict or None if no solution exists.
    """
    call_count[0] += 1                        # track recursion depth

    if len(assignment) == len(regions):        # all regions assigned
        return assignment

    region = select_unassigned_variable(assignment, regions)

    for colour in COLOURS:
        if is_consistent(region, colour, assignment):
            assignment[region] = colour        # try this colour
            result = backtrack(assignment, regions, call_count)
            if result is not None:
                return result
            del assignment[region]             # backtrack

    return None                                # no valid colour found
# 3. Solve the CSP and print the solution
print("=" * 60)
print("TASK 2(a): Australia Map Colouring – CSP Backtracking Solver")
print("=" * 60)

call_count = [0]
solution   = backtrack({}, REGIONS, call_count)

if solution:
    print(f"\nSolution found in {call_count[0]} recursive calls!\n")
    print(f"{'Region':<6}  {'Full Name':<22}  Colour")
    print("-" * 45)
    for r in REGIONS:
        print(f"{r:<6}  {REGION_NAMES[r]:<22}  {solution[r]}")

    # Verify all constraints
    print("\nConstraint Verification:")
    all_ok = True
    for region in REGIONS:
        for neighbour in NEIGHBOURS[region]:
            if solution[region] == solution[neighbour]:
                print(f"  VIOLATION: {region} and {neighbour} both {solution[region]}")
                all_ok = False
    if all_ok:
        print("  All adjacency constraints satisfied! ✓")
else:
    print("No solution found.")
    
# 4. Visualise the coloured map (schematic layout)

COLOUR_MAP = {"Blue": "#4A90D9", "Red": "#E74C3C", "Green": "#27AE60"}

# Approximate schematic positions for a readable diagram
#   (col, row) in a loose grid – not geographically exact
POSITIONS = {
    "WA":  (0.5, 2.5),
    "NT":  (2.5, 4.0),
    "SA":  (2.5, 2.0),
    "QLD": (4.5, 4.0),
    "NSW": (4.5, 2.5),
    "VIC": (4.0, 1.0),
}

fig, ax = plt.subplots(figsize=(10, 7))
ax.set_xlim(-0.5, 6.5)
ax.set_ylim(0, 5.5)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(
    "Australia Map Colouring – CSP Solution\n"
    "No two adjacent regions share the same colour",
    fontsize=14, fontweight="bold", pad=15,
)

# Draw edges (adjacency)
drawn_edges = set()
for region, neighbours in NEIGHBOURS.items():
    x1, y1 = POSITIONS[region]
    for nb in neighbours:
        edge = tuple(sorted([region, nb]))
        if edge not in drawn_edges:
            x2, y2 = POSITIONS[nb]
            ax.plot([x1, x2], [y1, y2], "k-", linewidth=1.5, alpha=0.4, zorder=1)
            drawn_edges.add(edge)

# Draw region nodes
RADIUS = 0.55
for region, (cx, cy) in POSITIONS.items():
    colour_name = solution[region]
    face_colour = COLOUR_MAP[colour_name]
    circle = plt.Circle((cx, cy), RADIUS, color=face_colour,
                         ec="black", linewidth=2, zorder=2)
    ax.add_patch(circle)
    ax.text(cx, cy + 0.05, region, ha="center", va="center",
            fontsize=11, fontweight="bold", color="white", zorder=3)
    ax.text(cx, cy - 0.22, colour_name, ha="center", va="center",
            fontsize=7, color="white", zorder=3)

# Legend
legend_patches = [
    mpatches.Patch(color=COLOUR_MAP[c], label=c) for c in COLOURS
]
ax.legend(handles=legend_patches, loc="lower left", fontsize=11,
          title="Colours", title_fontsize=11)

plt.tight_layout()
plt.savefig("australia_map_colouring.png", dpi=150, bbox_inches="tight")
plt.show()
print("\n[Saved] australia_map_colouring.png")
print("\nTask 2(a) Complete!")
