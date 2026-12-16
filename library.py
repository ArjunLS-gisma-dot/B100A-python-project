"""Manage library data, loans, and persistence."""

import csv
from datetime import date, timedelta
from pathlib import Path

from book import Book
from loan import Loan
from member import Member


class Library:
    """Coordinate books, members, loans, and file storage."""

    BOOK_FIELDS = ["isbn", "title", "author", "year", "is_available"]
    MEMBER_FIELDS = ["member_id", "name", "email", "fines"]
    LOAN_FIELDS = [
        "loan_id",
        "isbn",
        "member_id",
        "borrow_date",
        "due_date",
        "return_date",
    ]

    def __init__(self, 
                 data_dir: str | Path | None = None,
                 loan_limit: int = 3, 
                 loan_days: int = 14, 
                 fine_rate: float = 1.0
                ) -> None:
        """Initialize an empty library.

        Args:
            data_dir: The directory containing library CSV files.
            loan_limit: The maximum active loans per member.
            loan_days: The standard loan duration in days.
            fine_rate: The daily fine rate.

        Raises:
            ValueError: If a library setting is invalid.
        """
        if isinstance(loan_limit, bool) or loan_limit <= 0:
            raise ValueError("Loan limit must be a positive integer.")
        if isinstance(loan_days, bool) or loan_days <= 0:
            raise ValueError("Loan duration must be a positive integer.")
        if isinstance(fine_rate, bool) or fine_rate < 0:
            raise ValueError("Fine rate cannot be negative.")

        self.data_dir = (
            Path(data_dir)
            if data_dir is not None
            else Path(__file__).resolve().parent / "data"
        )
        self.loan_limit = loan_limit
        self.loan_days = loan_days
        self.fine_rate = float(fine_rate)
        self.books: list[Book] = []
        self.members: list[Member] = []
        self.loans: list[Loan] = []

    def load_data(self) -> None:
        """Load books, members, and loans from CSV files.

        Raises:
            OSError: If the data directory cannot be accessed.
            ValueError: If a CSV file contains invalid data.
        """
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.books = self._load_rows(
            self.data_dir / "books.csv",
            self.BOOK_FIELDS,
            Book.from_row,
        )
        self.members = self._load_rows(
            self.data_dir / "members.csv",
            self.MEMBER_FIELDS,
            Member.from_row,
        )
        self.loans = self._load_rows(
            self.data_dir / "loans.csv",
            self.LOAN_FIELDS,
            Loan.from_row,
        )

    def save_data(self) -> None:
        """Save books, members, and loans to CSV files.

        Raises:
            OSError: If a CSV file cannot be written.
        """
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self._write_rows(
            self.data_dir / "books.csv",
            self.BOOK_FIELDS,
            [book.to_row() for book in self.books],
        )
        self._write_rows(
            self.data_dir / "members.csv",
            self.MEMBER_FIELDS,
            [member.to_row() for member in self.members],
        )
        self._write_rows(
            self.data_dir / "loans.csv",
            self.LOAN_FIELDS,
            [loan.to_row() for loan in self.loans],
        )

    def add_book(
        self,
        book: Book | str,
        title: str | None = None,
        author: str | None = None,
        year: int | None = None,
        available: bool = True,
    ) -> None:
        """Add a book to the library.

        Args:
            book: A Book instance or an ISBN string.
            title: The title when an ISBN is supplied.
            author: The author when an ISBN is supplied.
            year: The publication year when an ISBN is supplied.
            available: The availability when an ISBN is supplied.

        Raises:
            ValueError: If the book is invalid or already exists.
            OSError: If the data cannot be saved.
        """
        if isinstance(book, Book):
            new_book = book
        else:
            if title is None or author is None or year is None:
                raise ValueError("Title, author, and year are required.")
            new_book = Book(book, title, author, year, available)

        if any(item.isbn == new_book.isbn for item in self.books):
            raise ValueError(
                f"Book with ISBN {new_book.isbn} already exists."
            )
        self.books.append(new_book)
        self.save_data()

    def remove_book(self, isbn: str) -> None:
        """Remove an available book from the library.

        Args:
            isbn: The ISBN of the book to remove.

        Raises:
            ValueError: If the book is absent or currently on loan.
            OSError: If the data cannot be saved.
        """
        book = self._find_book_by_isbn(isbn)
        if not book.is_available():
            raise ValueError(f"Cannot remove {book.title}; it is on loan.")
        self.books.remove(book)
        self.save_data()

    def register_member(
        self,
        member: Member | str,
        name: str | None = None,
        email: str | None = None,
        fines: float = 0.0,
    ) -> None:
        """Register a member in the library.

        Args:
            member: A Member instance or a member identifier.
            name: The member name when an identifier is supplied.
            email: The email when an identifier is supplied.
            fines: The starting fine balance.

        Raises:
            ValueError: If the member is invalid or already exists.
            OSError: If the data cannot be saved.
        """
        if isinstance(member, Member):
            new_member = member
        else:
            if name is None or email is None:
                raise ValueError("Member name and email are required.")
            new_member = Member(member, name, email, fines)

        if any(
            item.member_id == new_member.member_id
            for item in self.members
        ):
            raise ValueError(
                f"Member with ID {new_member.member_id} already exists."
            )
        self.members.append(new_member)
        self.save_data()

    def find_book(
        self,
        query: str,
        search_by: str = "isbn",
    ) -> list[Book]:
        """Find books by ISBN, title, author, or all fields.

        Args:
            query: The search text.
            search_by: The field to search: isbn, title, author, or all.

        Returns:
            A list of matching books.

        Raises:
            ValueError: If the search field or query is invalid.
        """
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Search text must not be empty.")
        field = search_by.lower()
        if field not in {"isbn", "title", "author", "all"}:
            raise ValueError(
                "Search field must be ISBN, title, author, or all."
            )

        query = query.strip().lower()
        matches: list[Book] = []
        for book in self.books:
            values = {
                "isbn": book.isbn,
                "title": book.title,
                "author": book.author,
            }
            if field == "all":
                if any(query in value.lower() for value in values.values()):
                    matches.append(book)
            elif query in values[field].lower():
                matches.append(book)
        return matches

    def borrow_book(self, isbn: str, member_id: str) -> Loan:
        """Borrow a book for a member.

        Args:
            isbn: The ISBN of the book to borrow.
            member_id: The identifier of the borrowing member.

        Returns:
            The newly created loan.

        Raises:
            ValueError: If the book or member is unavailable or invalid.
            OSError: If the data cannot be saved.
        """
        book = self._find_book_by_isbn(isbn)
        member = self._find_member_by_id(member_id)
        active_loans = [
            loan
            for loan in self.loans
            if loan.member_id == member.member_id and not loan.is_returned()
        ]
        if len(active_loans) >= self.loan_limit:
            raise ValueError(
                f"{member.name} has reached the active loan limit."
            )
        if not book.is_available():
            raise ValueError(f"{book.title} is already on loan.")

        book.mark_borrowed()
        borrow_date = date.today()
        loan = Loan(
            loan_id=self._next_loan_id(),
            isbn=book.isbn,
            member_id=member.member_id,
            borrow_date=borrow_date,
            due_date=borrow_date + timedelta(days=self.loan_days),
        )
        self.loans.append(loan)
        self.save_data()
        self.log_loan(loan, "borrowed")
        return loan

    def return_book(self, isbn: str, member_id: str) -> float:
        """Return a loaned book and apply any late fine.

        Args:
            isbn: The ISBN of the book to return.
            member_id: The identifier of the borrowing member.

        Returns:
            The fine applied for this return.

        Raises:
            ValueError: If no active loan matches the arguments.
            OSError: If the data cannot be saved or logged.
        """
        book = self._find_book_by_isbn(isbn)
        member = self._find_member_by_id(member_id)
        loan = next(
            (
                item
                for item in self.loans
                if item.isbn == book.isbn
                and item.member_id == member.member_id
                and not item.is_returned()
            ),
            None,
        )
        if loan is None:
            raise ValueError(
                f"No active loan for ISBN {book.isbn} and member "
                f"{member.member_id}."
            )

        loan.close_loan()
        book.mark_returned()
        fine = loan.calculate_fine(self.fine_rate)
        if fine > 0:
            member.add_fine(fine)
        self.save_data()
        self.log_loan(loan, "returned")
        return fine

    def get_overdue_loans(self) -> list[Loan]:
        """Return all active overdue loans."""
        return [loan for loan in self.loans if loan.is_overdue()]

    def get_member_loans(self, member_id: str) -> list[Loan]:
        """Return all loans belonging to a member.

        Args:
            member_id: The member identifier.

        Returns:
            A list of the member's loans.

        Raises:
            ValueError: If the member does not exist.
        """
        member = self._find_member_by_id(member_id)
        return [
            loan for loan in self.loans if loan.member_id == member.member_id
        ]

    def log_loan(self, loan: Loan, action: str = "borrowed") -> None:
        """Append a loan event to the text history.

        Args:
            loan: The loan to record.
            action: The event description.

        Raises:
            ValueError: If the loan or action is invalid.
            OSError: If the history file cannot be written.
        """
        if not isinstance(loan, Loan):
            raise ValueError("A Loan instance is required.")
        if not isinstance(action, str) or not action.strip():
            raise ValueError("Log action must not be empty.")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        log_path = self.data_dir / "loan_history.txt"
        with log_path.open("a", encoding="utf-8") as history:
            history.write(
                f"{date.today().isoformat()} | {action.strip()} | "
                f"{loan.loan_id} | {loan.isbn} | {loan.member_id}\n"
            )

    def _load_rows(
        self,
        path: Path,
        fields: list[str],
        factory,
    ) -> list[object]:
        """Load model instances from a CSV file."""
        if not path.exists():
            return []
        try:
            with path.open("r", newline="", encoding="utf-8") as csv_file:
                reader = csv.DictReader(csv_file)
                if reader.fieldnames != fields:
                    raise ValueError(
                        f"{path.name} has invalid CSV headers."
                    )
                return [factory(row) for row in reader]
        except csv.Error as error:
            raise ValueError(f"{path.name} is not valid CSV.") from error

    def _write_rows(
        self,
        path: Path,
        fields: list[str],
        rows: list[dict[str, object]],
    ) -> None:
        """Write model rows to a CSV file."""
        with path.open("w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    def _find_book_by_isbn(self, isbn: str) -> Book:
        """Find a book by ISBN."""
        if not isinstance(isbn, str) or not isbn.strip():
            raise ValueError("ISBN must not be empty.")
        for book in self.books:
            if book.isbn == isbn.strip():
                return book
        raise ValueError(f"Book with ISBN {isbn} was not found.")

    def _find_member_by_id(self, member_id: str) -> Member:
        """Find a member by identifier.
        Args:
            member_id: The member identifier.

        Returns:
            The matching member.

        Raises:
            ValueError: If the ID is empty or no member matches."""
        if not isinstance(member_id, str) or not member_id.strip():
            raise ValueError("Member ID must not be empty.")
        for member in self.members:
            if member.member_id == member_id.strip():
                return member
        raise ValueError(f"Member with ID {member_id} was not found.")

    def _next_loan_id(self) -> str:
        """Return the next available loan identifier."""
        if not self.loans:
            return "1"
        numeric_ids = []
        for loan in self.loans:
            try:
                numeric_ids.append(int(loan.loan_id))
            except ValueError:
                continue
        return str(max(numeric_ids, default=0) + 1)
