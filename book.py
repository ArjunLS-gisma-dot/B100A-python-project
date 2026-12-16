"""Define the book model used by the library system."""


class Book:
    """Represent one book in the library."""

    def __init__(self, isbn: str, title: str, author: str, year: int, available: bool) -> None:
        """Initialize a book.

        Args:
            isbn: The book's ISBN.
            title: The book's title.
            author: The book's author.
            year: The publication year.
            available: Whether the book is currently available.

        Raises:
            ValueError: If a required field is invalid.
        """
        if not isinstance(isbn, str) or not isbn.strip():
            raise ValueError("ISBN must not be empty.")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Title must not be empty.")
        if not isinstance(author, str) or not author.strip():
            raise ValueError("Author must not be empty.")
        if isinstance(year, bool) or not isinstance(year, int):
            raise ValueError("Year must be an integer.")
        if year <= 0:
            raise ValueError("Year must be positive.")
        if not isinstance(available, bool):
            raise ValueError("Availability must be true or false.")

        self.isbn = isbn.strip()
        self.title = title.strip()
        self.author = author.strip()
        self.year = year
        self.available = available

    def is_available(self) -> bool:
        """Return whether the book is available."""
        return self.available

    def mark_borrowed(self) -> None:
        """Mark the book as borrowed.

        Raises:
            ValueError: If the book is already on loan.
        """
        if not self.available:
            raise ValueError(f"{self.title} is already on loan.")
        self.available = False

    def mark_returned(self) -> None:
        """Mark the book as returned.

        Raises:
            ValueError: If the book was not borrowed.
        """
        if self.available:
            raise ValueError(f"{self.title} was not borrowed.")
        self.available = True

    def to_row(self) -> dict[str, object]:
        """Return the book's CSV row data."""
        return {
            "isbn": self.isbn,
            "title": self.title,
            "author": self.author,
            "year": self.year,
            "is_available": self.available,
        }

    @classmethod
    def from_row(cls, row: dict[str, object]) -> "Book":
        """Create a book from CSV row data.

        Args:
            row: A dictionary containing book CSV fields.

        Returns:
            A book reconstructed from the row.

        Raises:
            ValueError: If the row contains invalid data.
        """
        try:
            year = int(str(row["year"]))
            availability = str(row["is_available"]).strip().lower()
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError("Invalid book CSV row.") from error

        if availability not in {"true", "false"}:
            raise ValueError("Invalid book availability value.")

        return cls(
            isbn=str(row["isbn"]),
            title=str(row["title"]),
            author=str(row["author"]),
            year=year,
            available=availability == "true",
        )

    def __str__(self) -> str:
        """Return a readable book description."""
        status = "available" if self.available else "on loan"
        return (
            f"{self.isbn} | {self.title} | {self.author} | "
            f"{self.year} | {status}"
        )
