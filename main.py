import json

try:
    import flet as ft
except Exception:
    print("Missing dependency 'flet'. Install dependencies with:")
    print("  pip install -r requirements.txt")
    raise SystemExit(1)

try:
    from rapidfuzz import process, fuzz
except Exception:
    print("Missing dependency 'rapidfuzz'. Install dependencies with:")
    print("  pip install -r requirements.txt")
    raise SystemExit(1)

def main(page: ft.Page):
    page.title = "Comic Bin Hunter"
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.scroll = ft.ScrollMode.ADAPTIVE

    try:
        with open("comics.json", "r") as f:
            comic_database = json.load(f)
    except FileNotFoundError:
        comic_database = {}

    results_column = ft.Column(spacing=10, horizontal_alignment=ft.CrossAxisAlignment.CENTER)

    def perform_search(e):
        results_column.controls.clear()
        search_query = search_input.value.strip()

        if not search_query:
            results_column.controls.append(ft.Text("Please enter a comic name.", color=ft.Colors.RED))
            page.update()
            return

        all_titles = list(comic_database.keys())

        fuzzy_results = process.extract(
            search_query, 
            all_titles, 
            scorer=fuzz.WRatio, 
            score_cutoff=60
        )

        if not fuzzy_results:
            results_column.controls.append(ft.Text("No matching series found.", color=ft.Colors.RED, size=16))
            page.update()
            return

        for matched_title, score, _ in fuzzy_results:
            series_data = comic_database[matched_title]
            keys_list = series_data.get("keys", [])
            needed_numbers = series_data.get("neededIssues", [])
            
            issue_rows = []

            if needed_numbers:
                issue_rows.append(ft.Text("PERSONAL WANT LIST:", size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_700))
                for issue_num in needed_numbers:
                    is_also_key = any(k["issueNumber"] == issue_num for k in keys_list)
                    sub_text = "⚠️ KEY ISSUE!" if is_also_key else "Standard issue needed for run"
                    
                    issue_rows.append(
                        ft.ListTile(
                            leading=ft.Icon(ft.Icons.CHECK, color=ft.Colors.GREEN),
                            title=ft.Text(f"Issue #{issue_num}", weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN),
                            subtitle=ft.Text(sub_text),
                            dense=True
                        )
                    )
                issue_rows.append(ft.Divider(height=10))

            if keys_list:
                issue_rows.append(ft.Text("POTENTIALLY VALUABLE ISSUES:", size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_700))
                for issue in keys_list:
                    if issue["issueNumber"] in needed_numbers:
                        continue
                        
                    issue_rows.append(
                        ft.ListTile(
                            leading=ft.Icon(ft.Icons.STAR, color=ft.Colors.AMBER),
                            title=ft.Text(f"Issue #{issue['issueNumber']}", weight=ft.FontWeight.BOLD),
                            subtitle=ft.Text(issue['keyDesc']),
                            dense=True
                        )
                    )

            subtitle_string = f"{len(keys_list)} Keys"
            if needed_numbers:
                subtitle_string += f" | 🎯 {len(needed_numbers)} NEEDED"

            comic_expansion_tile = ft.ExpansionTile(
                title=ft.Text(matched_title, size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE),
                subtitle=ft.Text(subtitle_string),
                controls=issue_rows,
                maintain_state=True
            )
            
            card_container = ft.Container(
                content=comic_expansion_tile,
                border=ft.Border(
                    top=ft.BorderSide(1, ft.Colors.GREY_300),
                    bottom=ft.BorderSide(1, ft.Colors.GREY_300),
                    left=ft.BorderSide(1, ft.Colors.GREY_300),
                    right=ft.BorderSide(1, ft.Colors.GREY_300)
                ),
                border_radius=8,
                width=350,
                padding=5
            )
            
            results_column.controls.append(card_container)

        page.update()

    # Input
    search_input = ft.TextField(
        label="Search Comic Series (e.g. uncanny)", 
        width=350,
        on_submit=perform_search
    )
    search_button = ft.Button("Search Database", on_click=perform_search)

    # Build Page
    page.add(
        ft.Container(height=30),
        ft.Text("🔍 Bin Hunter & Want List", size=24, weight=ft.FontWeight.BOLD),
        ft.Row([search_input, search_button], alignment=ft.MainAxisAlignment.CENTER, wrap=True),
        ft.Divider(height=20),
        results_column
    )

if __name__ == "__main__":
    ft.run(main)