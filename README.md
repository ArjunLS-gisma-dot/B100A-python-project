# Library Management System

A small command-line library management system written in Python. It manages books, registered members, book loans, overdue fines, and persistent CSV data.

## Features

- Add, remove, list, and search books by ISBN, title, author, or all fields.
- Register library members and track outstanding fines.
- Borrow and return books with a configurable loan period and active-loan limit.
- Identify overdue loans and calculate fines at the configured daily rate.
- Persist books, members, and loans in CSV files under `data/`.
- Record borrow and return events in `data/loan_history.txt`.
- Validate user input and reject duplicate or inconsistent records.

## Requirements

- Python 3.10 or later
- No third-party packages

## Run the application

From the project directory, run:

```powershell
python main.py
```

Use the numbered menu to perform library operations. Select `0` to exit.

## Data files

The application uses these files in the `data/` directory:

| File | Purpose |
| --- | --- |
| `books.csv` | Book details and availability status |
| `members.csv` | Member details and fine balances |
| `loans.csv` | Current and completed loan records |
| `loan_history.txt` | Append-only borrow and return events |

The CSV files are created automatically if they do not already exist. Keep their headers unchanged when editing them manually.

## Project structure

```text
book.py       Book model and book validation
member.py     Member model and fine handling
loan.py       Loan model, dates, overdue checks, and fine calculation
library.py    Library operations and CSV persistence
main.py       Interactive command-line menu
data/         Runtime CSV data and loan history
```

## Default rules

- Maximum active loans per member: 3
- Standard loan duration: 14 days
- Fine rate: 1.00 per late day

These values are configured in `Library` and can be changed when creating a `Library` instance.

## Notes

The application is designed as a simple local, single-user system. It does not include authentication, a graphical interface, a database server, or automated tests yet.
