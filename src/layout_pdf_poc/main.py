from rich.console import Console
from rich.panel import Panel

from layout_pdf_poc.cloud_store import QdrantLayoutStore
from layout_pdf_poc.parser import parse_pdf_layout
from layout_pdf_poc.sample_pdf import create_complex_sample_pdf

console = Console()

def run_poc() -> None:
    # Step 1: Complex PDF generate karein (aap yahan apna koi bhi real PDF path bhi de sakte hain)
    pdf_path = create_complex_sample_pdf()
    console.print(f"\n[bold cyan]1. PDF Ready:[/bold cyan] {pdf_path}")

    # Step 2: Layout-Aware Parsing (Text, Table, Chart alag-alag blocks mein)
    console.print("[bold cyan]2. Parsing layout with Gemini 2.5 Flash...[/bold cyan]")
    parsed_doc = parse_pdf_layout(pdf_path)

    for block in parsed_doc.blocks:
        console.print(
            Panel(
                block.content_markdown,
                title=f"[bold green]{block.block_type.upper()}[/bold green] | Page {block.page_number} | {block.section_title}",
                border_style="blue",
            )
        )

    # Step 3: Qdrant Cloud mein index karein
    console.print("\n[bold cyan]3. Indexing parsed blocks into Qdrant Cloud...[/bold cyan]")
    store = QdrantLayoutStore()
    store.index_blocks(parsed_doc.blocks)
    console.print("[bold green]✔ Indexed successfully in Qdrant Cloud![/bold green]\n")

    # Step 4: Live Queries test karein (Table query + Chart query)
    queries = [
        ("Q3 FY26 mein Net Profit aur UPI revenue kitna tha?", None),
        ("December mein monthly active merchants kitne lakhs the?", "chart"),
    ]

    for query, b_type in queries:
        filter_label = f"filter={b_type}" if b_type else "no filter"
        console.print(f"[bold yellow]Query ({filter_label}):[/bold yellow] {query}")
        hits = store.search(query, block_type=b_type, top_k=1)
        for hit in hits:
            console.print(
                Panel(
                    hit.content_markdown,
                    title=f"Top Match ({hit.block_type.upper()}) | Score: {hit.score}",
                    border_style="green",
                )
            )



if __name__ == "__main__":
    run_poc()