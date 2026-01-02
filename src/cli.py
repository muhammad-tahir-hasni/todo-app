"""CLI interface and display formatting for todo application.

This module handles all user-facing display formatting, including ASCII
table rendering for task lists.
"""


def display_tasks(tasks: list[dict]) -> None:
    """
    Display tasks in formatted ASCII table.

    Renders tasks with columns for ID, Status, Title, and Description.
    Includes header, separator lines, and summary footer. Status is shown
    with visual indicators: [ ] for incomplete, [✓] for complete.

    Args:
        tasks: List of task dictionaries with keys:
               id, title, description, status

    Returns:
        None (prints directly to console)
    """
    # Print header with centered title
    print("=" * 70)
    print("TODO LIST".center(70))
    print("=" * 70)

    # Handle empty task list
    if not tasks:
        print("No tasks found.\n")
        print("Use 'add' command to create your first task.")
        return

    # Print table header with column labels
    print(f"{'ID':<4} | {'Status':<6} | {'Title':<25} | {'Description':<30}")
    print("-" * 70)

    # Track completion statistics
    complete_count = 0

    # Print each task as a table row
    for task in tasks:
        # Determine status icon: [✓] for complete, [ ] for incomplete
        status_icon = "[✓]" if task["status"] == "complete" else "[ ]"
        if task["status"] == "complete":
            complete_count += 1

        # Truncate long titles and descriptions to fit columns
        title = task["title"][:25]
        description = task["description"][:30]

        # Print formatted row
        print(
            f"{task['id']:<4} | {status_icon:<6} | {title:<25} | "
            f"{description:<30}"
        )

    # Print summary footer with statistics
    print("-" * 70)
    incomplete_count = len(tasks) - complete_count
    print(
        f"Total: {len(tasks)} tasks ({complete_count} complete, "
        f"{incomplete_count} incomplete)"
    )
