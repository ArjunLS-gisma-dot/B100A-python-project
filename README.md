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

## Example session

The session below uses the sample records in `data/`. The menu is printed again after every action, but it is shown only once here to keep the example short. Dates depend on the day you run it, and this session was run on 2026-12-13.

```text
$ python main.py

Library System
1. Add book
2. Remove book
3. List books
4. Register member
5. Search books
6. Borrow book
7. Return book
8. View overdue loans
9. View member loans
10. Pay fines
0. Exit
Choose an option: 3
ISBN           Title               Author           Year  Status
-----------------------------------------------------------------
9780000000011  Pride and Prejudice  Jane Austen      1813  on loan
9780000000028  Frankenstein         Mary Shelley     1818  available
9780000000035  Dracula              Bram Stoker      1897  on loan
9780000000042  Moby Dick            Herman Melville  1851  available
9780000000059  Emma                 Jane Austen      1815  available
9780000000066  Great Expectations   Charles Dickens  1861  available

Choose an option: 8
1 | 9780000000011 | M001 | borrowed 2026-11-01 | due 2026-11-15

Choose an option: 9
Member ID: M003
3 | 9780000000028 | M003 | borrowed 2026-10-01 | returned 2026-10-20
Outstanding fines: 5.00

Choose an option: 10
Member ID: M003
Payment amount: 5
Payment recorded.

Choose an option: 10
Member ID: M003
Payment amount: nan
Error: Payment amount must be positive.

Choose an option: 0
Goodbye.
```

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

## References and acknowledgements

- Das, U., Lawson, A., Mayfield, C. and Norouzi, N. (2024) *Introduction to Python Programming*. OpenStax.
- Python Software Foundation (n.d.) *The Python Standard Library: csv, datetime, pathlib, math*. Available at: https://docs.python.org/3/library/.
- van Rossum, G., Warsaw, B. and Coghlan, N. (2001) *PEP 8 - Style Guide for Python Code*. Available at: https://peps.python.org/pep-0008/.
- Goodger, D. and van Rossum, G. (2001) *PEP 257 - Docstring Conventions*. Available at: https://peps.python.org/pep-0257/.

The design and code are my own work. The sources above were used for reference only.
