"""
Limkokwing Library Digital System
==================================
A simulated async API for managing books, borrowing, returning,
overdue tracking, and fines — all from the terminal.

Endpoints simulated:
  GET    /books          - Search books by title, author, or category
  POST   /borrow         - Borrow a book
  POST   /return         - Return a book
  GET    /overdue        - View overdue books and fines
  GET    /books/{id}     - Get details of a specific book
"""

import asyncio
import json
from datetime import date, timedelta
from typing import Optional

# ─────────────────────────────────────────────
#  DATA STORE  (in-memory "database")
# ─────────────────────────────────────────────

BOOKS: dict[int, dict] = {
    1: {"id": 1, "title": "Clean Code", "author": "Robert C. Martin",
        "category": "Programming", "available": True},
    2: {"id": 2, "title": "The Pragmatic Programmer", "author": "David Thomas",
        "category": "Programming", "available": True},
    3: {"id": 3, "title": "Introduction to Algorithms", "author": "Thomas Cormen",
        "category": "Computer Science", "available": True},
    4: {"id": 4, "title": "Design Patterns", "author": "Gang of Four",
        "category": "Programming", "available": True},
    5: {"id": 5, "title": "The Great Gatsby", "author": "F. Scott Fitzgerald",
        "category": "Fiction", "available": True},
    6: {"id": 6, "title": "Sapiens", "author": "Yuval Noah Harari",
        "category": "History", "available": True},
    7: {"id": 7, "title": "Atomic Habits", "author": "James Clear",
        "category": "Self-Help", "available": True},
    8: {"id": 8, "title": "Python Crash Course", "author": "Eric Matthes",
        "category": "Programming", "available": True},
}

# Borrowed records: { record_id: { user_id, book_id, borrow_date, due_date } }
BORROWED: dict[int, dict] = {}
_record_counter: int = 0

FINE_PER_DAY: float = 1.50  # RM per overdue day
LOAN_PERIOD_DAYS: int = 14


# ─────────────────────────────────────────────
#  HELPER UTILITIES
# ─────────────────────────────────────────────

def _next_record_id() -> int:
    global _record_counter
    _record_counter += 1
    return _record_counter


def _pretty(data: dict | list) -> str:
    """Pretty-print a dict or list as JSON."""
    return json.dumps(data, indent=2, default=str)


def _separator(title: str = "") -> None:
    width = 55
    if title:
        pad = (width - len(title) - 2) // 2
        print("\n" + "─" * pad + f" {title} " + "─" * pad)
    else:
        print("\n" + "─" * width)


# ─────────────────────────────────────────────
#  ENDPOINT HANDLERS  (async)
# ─────────────────────────────────────────────

async def get_books(
    query: Optional[str] = None,
    field: str = "title"
) -> dict:
    """
    GET /books
    ----------
    Search the catalogue. If no query, return all books.

    Inputs  : query (str) — search term
              field (str) — 'title' | 'author' | 'category'
    Outputs : { status, count, results: [ book, ... ] }
    """
    await asyncio.sleep(0.05)           # simulate network I/O

    if query:
        q = query.lower()
        results = [
            b for b in BOOKS.values()
            if q in str(b.get(field, "")).lower()
        ]
    else:
        results = list(BOOKS.values())

    return {
        "status": 200,
        "message": "OK",
        "count": len(results),
        "results": results
    }


async def get_book_by_id(book_id: int) -> dict:
    """
    GET /books/{id}
    ---------------
    Fetch a single book by its ID.

    Inputs  : book_id (int)
    Outputs : { status, book } or { status, error }
    """
    await asyncio.sleep(0.05)

    book = BOOKS.get(book_id)
    if not book:
        return {"status": 404, "error": f"Book with ID {book_id} not found."}
    return {"status": 200, "message": "OK", "book": book}


async def post_borrow(user_id: str, book_id: int) -> dict:
    """
    POST /borrow
    ------------
    Borrow an available book for a user.

    Inputs  : user_id (str) — borrower's ID or name
              book_id (int) — book to borrow
    Outputs : { status, message, record } or { status, error }
    """
    await asyncio.sleep(0.1)            # simulate DB write delay

    book = BOOKS.get(book_id)
    if not book:
        return {"status": 404, "error": f"Book ID {book_id} does not exist."}
    if not book["available"]:
        return {"status": 409, "error": f"'{book['title']}' is already borrowed."}

    # Mark unavailable
    BOOKS[book_id]["available"] = False

    record_id = _next_record_id()
    borrow_date = date.today()
    due_date = borrow_date + timedelta(days=LOAN_PERIOD_DAYS)

    BORROWED[record_id] = {
        "record_id": record_id,
        "user_id": user_id,
        "book_id": book_id,
        "book_title": book["title"],
        "borrow_date": str(borrow_date),
        "due_date": str(due_date),
    }

    return {
        "status": 201,
        "message": f"'{book['title']}' successfully borrowed.",
        "record": BORROWED[record_id],
    }


async def post_return(record_id: int) -> dict:
    """
    POST /return
    ------------
    Return a borrowed book. Calculates fine if overdue.

    Inputs  : record_id (int) — the borrow record ID
    Outputs : { status, message, fine_rm } or { status, error }
    """
    await asyncio.sleep(0.1)

    record = BORROWED.get(record_id)
    if not record:
        return {"status": 404, "error": f"Borrow record {record_id} not found."}

    due_date = date.fromisoformat(record["due_date"])
    today = date.today()
    overdue_days = max(0, (today - due_date).days)
    fine = round(overdue_days * FINE_PER_DAY, 2)

    # Mark book available again
    BOOKS[record["book_id"]]["available"] = True
    del BORROWED[record_id]

    msg = f"'{record['book_title']}' returned successfully."
    if overdue_days > 0:
        msg += f" Overdue by {overdue_days} day(s). Fine: RM {fine:.2f}"
    else:
        msg += " No fine — returned on time."

    return {
        "status": 200,
        "message": msg,
        "overdue_days": overdue_days,
        "fine_rm": fine,
    }


async def get_overdue() -> dict:
    """
    GET /overdue
    ------------
    List all currently overdue borrow records and their fines.

    Inputs  : none
    Outputs : { status, count, records: [ overdue_record, ... ] }
    """
    await asyncio.sleep(0.05)

    today = date.today()
    overdue_list = []

    for rec in BORROWED.values():
        due_date = date.fromisoformat(rec["due_date"])
        overdue_days = (today - due_date).days
        if overdue_days > 0:
            overdue_list.append({
                **rec,
                "overdue_days": overdue_days,
                "fine_rm": round(overdue_days * FINE_PER_DAY, 2),
            })

    return {
        "status": 200,
        "count": len(overdue_list),
        "records": overdue_list,
    }


# ─────────────────────────────────────────────
#  CONCURRENT DEMO  (multiple users at once)
# ─────────────────────────────────────────────

async def simulate_concurrent_borrowing() -> None:
    """
    Demonstrates multiple users borrowing/returning books
    concurrently using asyncio.gather().
    """
    _separator("CONCURRENT USER SIMULATION")
    print("Simulating 3 users borrowing books simultaneously...\n")

    tasks = [
        post_borrow("Alice", 1),
        post_borrow("Bob", 2),
        post_borrow("Charlie", 3),
    ]

    results = await asyncio.gather(*tasks)
    for r in results:
        print(f"  [{r['status']}] {r.get('message', r.get('error'))}")

    print("\nNow all three users return their books concurrently...\n")

    return_tasks = [
        post_return(1),
        post_return(2),
        post_return(3),
    ]

    return_results = await asyncio.gather(*return_tasks)
    for r in return_results:
        print(f"  [{r['status']}] {r.get('message', r.get('error'))}")


# ─────────────────────────────────────────────
#  INTERACTIVE TERMINAL MENU
# ─────────────────────────────────────────────

async def interactive_menu() -> None:
    print("\n" + "=" * 55)
    print("   LIMKOKWING LIBRARY DIGITAL SYSTEM  v1.0")
    print("=" * 55)

    while True:
        print("\n  Main Menu")
        print("  ─────────")
        print("  1. Search / Browse books")
        print("  2. View a book by ID")
        print("  3. Borrow a book")
        print("  4. Return a book")
        print("  5. View overdue books & fines")
        print("  6. Run concurrent user demo")
        print("  0. Exit")
        print()

        choice = input("  Enter choice: ").strip()

        # ── 1. Search books ──────────────────────────────
        if choice == "1":
            _separator("SEARCH BOOKS")
            print("  Search by: (1) title  (2) author  (3) category  (4) all")
            field_choice = input("  Select field [default: all]: ").strip()
            field_map = {"1": "title", "2": "author", "3": "category"}
            field = field_map.get(field_choice, None)

            if field:
                query = input(f"  Enter {field} to search: ").strip()
                response = await get_books(query=query, field=field)
            else:
                response = await get_books()

            print()
            if response["count"] == 0:
                print("  No books found.")
            else:
                print(f"  Found {response['count']} book(s):\n")
                for b in response["results"]:
                    status = "✓ Available" if b["available"] else "✗ Borrowed"
                    print(f"  [{b['id']}] {b['title']}")
                    print(f"       Author   : {b['author']}")
                    print(f"       Category : {b['category']}")
                    print(f"       Status   : {status}")
                    print()

        # ── 2. Book by ID ────────────────────────────────
        elif choice == "2":
            _separator("BOOK DETAILS")
            try:
                bid = int(input("  Enter Book ID: ").strip())
            except ValueError:
                print("  ✗ Invalid ID — must be a number.")
                continue
            response = await get_book_by_id(bid)
            if response["status"] == 200:
                b = response["book"]
                status = "✓ Available" if b["available"] else "✗ Borrowed"
                print(f"\n  ID       : {b['id']}")
                print(f"  Title    : {b['title']}")
                print(f"  Author   : {b['author']}")
                print(f"  Category : {b['category']}")
                print(f"  Status   : {status}")
            else:
                print(f"  ✗ {response['error']}")

        # ── 3. Borrow ────────────────────────────────────
        elif choice == "3":
            _separator("BORROW A BOOK")
            user_id = input("  Your name / Student ID: ").strip()
            if not user_id:
                print("  ✗ User ID cannot be empty.")
                continue
            try:
                book_id = int(input("  Enter Book ID to borrow: ").strip())
            except ValueError:
                print("  ✗ Invalid book ID.")
                continue

            response = await post_borrow(user_id, book_id)
            print()
            if response["status"] == 201:
                rec = response["record"]
                print(f"  ✓ {response['message']}")
                print(f"    Borrow Record ID : {rec['record_id']}")
                print(f"    Borrowed on      : {rec['borrow_date']}")
                print(f"    Due back by      : {rec['due_date']}")
                print(f"    (Loan period     : {LOAN_PERIOD_DAYS} days)")
            else:
                print(f"  ✗ [{response['status']}] {response['error']}")

        # ── 4. Return ────────────────────────────────────
        elif choice == "4":
            _separator("RETURN A BOOK")

            # Show currently borrowed books
            if BORROWED:
                print("  Currently borrowed records:\n")
                for rid, rec in BORROWED.items():
                    print(f"    Record {rid}: '{rec['book_title']}'"
                          f" — borrowed by {rec['user_id']}"
                          f" | Due: {rec['due_date']}")
                print()
            else:
                print("  No books currently borrowed.\n")
                continue

            try:
                record_id = int(input("  Enter Borrow Record ID to return: ").strip())
            except ValueError:
                print("  ✗ Invalid record ID.")
                continue

            response = await post_return(record_id)
            print()
            if response["status"] == 200:
                print(f"  ✓ {response['message']}")
            else:
                print(f"  ✗ [{response['status']}] {response['error']}")

        # ── 5. Overdue ───────────────────────────────────
        elif choice == "5":
            _separator("OVERDUE BOOKS & FINES")
            response = await get_overdue()
            print()
            if response["count"] == 0:
                print("  No overdue books at the moment.")
            else:
                print(f"  {response['count']} overdue record(s) found:\n")
                for rec in response["records"]:
                    print(f"  Record {rec['record_id']}: '{rec['book_title']}'")
                    print(f"    Borrowed by  : {rec['user_id']}")
                    print(f"    Due date     : {rec['due_date']}")
                    print(f"    Overdue days : {rec['overdue_days']}")
                    print(f"    Fine         : RM {rec['fine_rm']:.2f}")
                    print()

        # ── 6. Concurrent demo ───────────────────────────
        elif choice == "6":
            await simulate_concurrent_borrowing()

        # ── 0. Exit ──────────────────────────────────────
        elif choice == "0":
            print("\n  Goodbye! Thank you for using the Limkokwing Library System.\n")
            break

        else:
            print("  ✗ Invalid choice. Please try again.")


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    asyncio.run(interactive_menu())
