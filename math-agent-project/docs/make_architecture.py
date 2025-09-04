import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# Define node positions (x,y)
nodes = {
    "User": (0, 4),
    "FastAPI Gateway\n(Input Guardrail)": (3, 4),
    "LangGraph Agent": (6, 4),
    "Knowledge Base\n(ChromaDB)": (9, 5.5),
    "MCP Search Server\n(Tavily)": (9, 2.5),
    "Feedback DB\n(SQLite)": (6, 1),
    "Frontend UI\n(React)": (0, 1)
}

def draw_architecture():
    fig, ax = plt.subplots(figsize=(12, 8))

    # Draw nodes
    for name, (x, y) in nodes.items():
        ax.add_patch(mpatches.FancyBboxPatch(
            (x - 1, y - 0.5), 2, 1,
            boxstyle="round,pad=0.2",
            fc="lightblue", ec="navy", lw=1.5
        ))
        ax.text(x, y, name, ha="center", va="center", fontsize=10, weight="bold")

    # Arrow helper
    def arrow(src, dst, label=None, y_offset=0):
        x1, y1 = nodes[src]
        x2, y2 = nodes[dst]
        ax.annotate("",
            xy=(x2 - 1, y2 + y_offset), xycoords="data",
            xytext=(x1 + 1, y1 + y_offset), textcoords="data",
            arrowprops=dict(arrowstyle="->", lw=1.5, color="black")
        )
        if label:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + y_offset + 0.2,
                    label, fontsize=9, ha="center")

    # Draw connections
    arrow("User", "FastAPI Gateway\n(Input Guardrail)", "Question")
    arrow("FastAPI Gateway\n(Input Guardrail)", "LangGraph Agent", "Validated Input")
    arrow("LangGraph Agent", "Knowledge Base\n(ChromaDB)", "Retrieve")
    arrow("LangGraph Agent", "MCP Search Server\n(Tavily)", "Fallback Search")
    arrow("LangGraph Agent", "FastAPI Gateway\n(Input Guardrail)", "Final Answer", y_offset=-0.5)
    arrow("Frontend UI\n(React)", "FastAPI Gateway\n(Input Guardrail)", "Question / Feedback")
    arrow("FastAPI Gateway\n(Input Guardrail)", "Frontend UI\n(React)", "Answer")
    arrow("Frontend UI\n(React)", "Feedback DB\n(SQLite)", "Feedback")
    arrow("LangGraph Agent", "Feedback DB\n(SQLite)", "DSPy Optimization")

    # Style
    ax.set_xlim(-1, 11)
    ax.set_ylim(0, 7)
    ax.axis("off")
    plt.title("Architecture: Math Routing Agent", fontsize=14, weight="bold")

    # Save figure
    out_path = 'docs/architecture.png'
    plt.savefig(out_path, bbox_inches="tight")
    print(f"Diagram saved to {out_path}")

if __name__ == "__main__":
    draw_architecture()