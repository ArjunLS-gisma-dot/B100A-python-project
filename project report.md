# Project Report: Library Management System

## 1. Project overview

The Library Management System is a local command-line application that supports common library tasks: maintaining a catalogue of books, registering members, lending and returning books, tracking overdue loans, and collecting fines. The system is implemented in Python using object-oriented models and CSV files for persistence.

## 2. Objectives

The project aims to:

1. Provide a simple menu-driven interface for library staff.
2. Keep book availability synchronized with loan activity.
3. Maintain member records and outstanding fine balances.
4. Persist data between application runs without requiring external services.
5. Validate invalid input and prevent inconsistent operations such as lending an unavailable book.

## 3. System architecture

The application is divided into model, service, and interface responsibilities:

| Component | Responsibility |
| --- | --- |
| `Book` | Stores book metadata, availability, and book state transitions. |
| `Member` | Stores member details and manages fine balances and payments. |
| `Loan` | Stores loan dates, return state, overdue calculations, and fine calculations. |
| `Library` | Coordinates books, members, loans, validation, persistence, and event logging. |
| `main.py` | Provides the interactive command-line menu and collects user input. |

The `Library` class is the central service layer. It loads CSV data at startup, updates in-memory objects during operations, and saves changes back to disk.

## 4. Functional behaviour

### Book management

Books are identified by ISBN. The system supports adding books, removing available books, listing books, and case-insensitive partial searches by ISBN, title, author, or all searchable fields. Duplicate ISBN values are rejected, and books currently on loan cannot be removed.

### Member management

Members are identified by a member ID. Each member has a name, email address, and non-negative fine balance. Fines can be added when an overdue book is returned and reduced through the payment menu.

### Borrowing and returning

When a book is borrowed, the system checks that the book and member exist, that the book is available, and that the member has not reached the active-loan limit. A new loan receives a numeric identifier, a borrow date, and a due date 14 days later by default.

When a book is returned, the matching active loan is closed, the book becomes available, and any late fine is added to the member's balance. Borrow and return events are appended to `loan_history.txt`.

## 5. Data persistence

CSV storage is used to keep the project lightweight and easy to inspect. The expected schemas are:

- `books.csv`: `isbn`, `title`, `author`, `year`, `is_available`
- `members.csv`: `member_id`, `name`, `email`, `fines`
- `loans.csv`: `loan_id`, `isbn`, `member_id`, `borrow_date`, `due_date`, `return_date`

Dates are stored in ISO `YYYY-MM-DD` format. An empty `return_date` indicates an active loan. Missing CSV files are treated as empty datasets and are created when data is saved.

## 6. Validation and error handling

The models and service layer validate required strings, numeric values, dates, Boolean availability values, duplicate identifiers, and invalid state transitions. The command-line application catches `ValueError` and `OSError` exceptions and displays an error without terminating the menu loop.

Examples of prevented errors include:

- Empty ISBN, member ID, title, author, or email values.
- Negative years, fines, fine rates, or payments.
- Returning a book with no matching active loan.
- Borrowing an unavailable book.
- Paying more than the outstanding fine balance.
- Loading CSV files with incorrect headers or invalid values.

## 7. Technology stack

- Language: Python 3.10+
- Interface: Command-line menu
- Persistence: Python `csv` module and text-file logging
- Standard-library modules: `csv`, `datetime`, and `pathlib`
- External dependencies: None

## 8. Current limitations

- The application is intended for local, single-user use.
- There is no authentication or role-based access control.
- CSV files do not provide database-level concurrency or transaction guarantees.
- There is no graphical or web interface.
- Automated unit and integration tests have not been included in the current project.
- Email format validation is limited to checking that the field is not empty.

## 9. Suggested future improvements

1. Add automated tests for models, persistence, and menu workflows.
2. Replace CSV persistence with SQLite for stronger consistency and querying.
3. Add authentication and librarian/member roles.
4. Add configurable settings through a configuration file or command-line options.
5. Improve reporting with summaries of catalogue size, active loans, overdue loans, and collected fines.
6. Add a graphical or web-based user interface.

## 10. Reflection

The hardest part of this project was handling bad input. I first checked only for obvious problems such as empty values or negative numbers. Then I found that `nan` slipped through those checks, which taught me that valid-looking input can still break a program, and that I need to test unusual values on purpose.

I also learned from repeated code. The same member search appeared in two functions in `main.py`. Moving it into one public method in `Library` made the code shorter and means a future fix only has to be made once. I also learned that a method starting with `_` is meant for internal use, so `main.py` should not call it.

Some things are still unfinished. The email check only tests for an `@` and a dot, so it accepts some invalid addresses. There are no automated tests yet. If I continued, I would add unit tests with `unittest` and a stronger email check once I have learned regular expressions.

## 11. Conclusion

The project provides a clear and maintainable foundation for a small library system. Its model classes isolate domain rules, the `Library` class centralizes operations and persistence, and the command-line interface keeps the application easy to run without external dependencies.
