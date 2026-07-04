# Limkokwing Library Digital System

A terminal-based library management API simulation built with Python's asynchronous programming features. This project was developed as part of a university assignment to demonstrate API design, async programming, and library management concepts.

---

## Project Description

The Limkokwing Library Digital System is a command-line application that simulates a RESTful API for managing a university library. It allows staff and students to search for books, borrow and return them, and track overdue fines — all from the terminal.

The system demonstrates how modern APIs work, how asynchronous programming enables multiple users to interact with the system simultaneously, and how data can be structured and exchanged using JSON.

---

## Features

- **Search books** by title, author, or category
- **Borrow books** with automatic due-date calculation (14-day loan period)
- **Return books** with overdue fine calculation (RM 1.50/day)
- **View overdue records** and outstanding fines
- **Concurrent user simulation** — demonstrates multiple users borrowing books at the same time using `asyncio.gather()`
- Type-annotated Python code throughout

---

## API Endpoints (Simulated)

| Method | Endpoint        | Description                          |
|--------|-----------------|--------------------------------------|
| GET    | /books          | Search or browse all books           |
| GET    | /books/{id}     | Get details of a specific book       |
| POST   | /borrow         | Borrow a book (requires user + book ID) |
| POST   | /return         | Return a borrowed book               |
| GET    | /overdue        | View all overdue records and fines   |

### Endpoint Details

**GET /books**
- Purpose: Search the catalogue by title, author, or category
- Input: optional query string and field name
- Output: `{ status, count, results: [ book, ... ] }`

**GET /books/{id}**
- Purpose: Retrieve a single book's full details
- Input: book ID (integer)
- Output: `{ status, book }` or `{ status, error }`

**POST /borrow**
- Purpose: Borrow an available book for a user
- Input: `user_id` (string), `book_id` (integer)
- Output: `{ status, message, record: { record_id, borrow_date, due_date } }`

**POST /return**
- Purpose: Return a borrowed book; calculate fine if overdue
- Input: `record_id` (integer)
- Output: `{ status, message, overdue_days, fine_rm }`

**GET /overdue**
- Purpose: List all currently overdue loans with fines
- Input: none
- Output: `{ status, count, records: [ overdue_record, ... ] }`

---

## How to Run

### Requirements
- Python 3.10 or higher (uses built-in `asyncio`, `json`, `datetime` — no extra installs needed)

### Run the application
```bash
python main.py
```

You will see an interactive menu:
```
=======================================================
   LIMKOKWING LIBRARY DIGITAL SYSTEM  v1.0
=======================================================

  Main Menu
  ─────────
  1. Search / Browse books
  2. View a book by ID
  3. Borrow a book
  4. Return a book
  5. View overdue books & fines
  6. Run concurrent user demo
  0. Exit
```

### Example Flow
1. Choose `1` to browse available books
2. Choose `3`, enter your name and a book ID to borrow it — you'll receive a **Record ID**
3. Choose `4`, enter the Record ID to return the book
4. Choose `5` to see any overdue books and fines
5. Choose `6` to watch 3 users borrow and return books concurrently

---

## Project Structure

```
limkokwing-library/
├── main.py         # Full application — endpoints, async logic, terminal UI
└── README.md       # Project documentation
```

---

## Key Concepts Demonstrated

### Asynchronous Programming
All endpoint functions use `async/await`. The concurrent demo uses `asyncio.gather()` to fire multiple borrow requests simultaneously — just as a real API handles concurrent HTTP requests.

```python
results = await asyncio.gather(
    post_borrow("Alice", 1),
    post_borrow("Bob", 2),
    post_borrow("Charlie", 3),
)
```

### Type Annotations
Every function includes Python type hints for parameters and return types, improving code clarity and IDE support.

```python
async def post_borrow(user_id: str, book_id: int) -> dict:
```

### JSON-style Responses
All handlers return structured dictionaries mirroring real REST API JSON responses, with HTTP-style status codes (200, 201, 404, 409).

---

## SDG Alignment

This project aligns with **SDG 4 — Quality Education**. By digitising library access at Limkokwing University, the system makes educational resources more accessible, reduces barriers caused by manual record-keeping, and supports an inclusive learning environment for all students and staff.

---

## Reflection

APIs improve efficiency in university services like libraries by decoupling the front-end interface from the back-end data. Instead of every staff member needing direct database access, the API exposes clean, secure endpoints that any authorised client can call. This means the library's catalogue can be accessed from a web portal, a mobile app, or a terminal — all through the same API layer.

**Challenges faced:**
- Structuring JSON responses consistently across all endpoints required careful planning upfront
- Handling concurrent borrow requests for the same book required ensuring the availability flag is checked and updated atomically before other coroutines proceed
- Deciding what data belongs in the request versus the response (e.g., should the due date be sent by the client or calculated server-side?)

**One improvement for expansion:** If the library expanded to multiple branches, I would replace the in-memory dictionary store with a proper async database (such as PostgreSQL with `asyncpg`) and add JWT-based authentication so each user's session is secure and their borrow history persists across restarts.

---

## Author

Student project — Limkokwing University of Creative Technology  
Assignment: API Design and Asynchronous Programming

---

## License

MIT License — free to use for educational purposes.
