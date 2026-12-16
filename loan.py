"""Define the loan model used by the library system."""

from datetime import date, datetime


class Loan:
    """Represent one book loan."""

    def __init__(self, loan_id: str, isbn: str, member_id: str, borrow_date: date, due_date: date, return_date: date | None = None) -> None:
        """Initialize a loan.

        Args:
            loan_id: The loan's unique identifier.
            isbn: The borrowed book's ISBN.
            member_id: The borrowing member's identifier.
            borrow_date: The date the loan began.
            due_date: The date the loan is due.
            return_date: The date the loan ended, if returned.

        Raises:
            ValueError: If a required field or date is invalid.
        """
        if not isinstance(loan_id, str) or not loan_id.strip():
            raise ValueError("Loan ID must not be empty.")
        if not isinstance(isbn, str) or not isbn.strip():
            raise ValueError("ISBN must not be empty.")
        if not isinstance(member_id, str) or not member_id.strip():
            raise ValueError("Member ID must not be empty.")

        borrow_date = self._parse_date(borrow_date, "Borrow date")
        due_date = self._parse_date(due_date, "Due date")
        if return_date is not None:
            return_date = self._parse_date(return_date, "Return date")
        if due_date < borrow_date:
            raise ValueError("Due date cannot precede the borrow date.")
        if return_date is not None and return_date < borrow_date:
            raise ValueError("Return date cannot precede the borrow date.")

        self.loan_id = loan_id.strip()
        self.isbn = isbn.strip()
        self.member_id = member_id.strip()
        self.borrow_date = borrow_date
        self.due_date = due_date
        self.return_date = return_date

    def is_returned(self) -> bool:
        """Return whether the loan has been closed."""
        return self.return_date is not None

    def is_overdue(self) -> bool:
        """Return whether an active loan is past its due date."""
        return not self.is_returned() and date.today() > self.due_date

    def days_late(self) -> int:
        """Return the number of days the loan was or is late."""
        comparison_date = self.return_date or date.today()
        return max(0, (comparison_date - self.due_date).days)

    def calculate_fine(self, rate: float) -> float:
        """Calculate the fine for the loan.

        Args:
            rate: The daily fine rate.

        Returns:
            The fine amount for the number of late days.

        Raises:
            ValueError: If the rate is negative.
        """
        if isinstance(rate, bool):
            raise ValueError("Fine rate cannot be negative.")
        try:
            daily_rate = float(rate)
        except (TypeError, ValueError) as error:
            raise ValueError("Fine rate cannot be negative.") from error
        if daily_rate < 0:
            raise ValueError("Fine rate cannot be negative.")
        return self.days_late() * daily_rate

    def close_loan(self) -> None:
        """Close the loan using the current date.

        Raises:
            ValueError: If the loan is already returned.
        """
        if self.is_returned():
            raise ValueError("Loan is already returned.")
        self.return_date = date.today()

    def to_row(self) -> dict[str, object]:
        """Return the loan's CSV row data."""
        return {
            "loan_id": self.loan_id,
            "isbn": self.isbn,
            "member_id": self.member_id,
            "borrow_date": self.borrow_date.isoformat(),
            "due_date": self.due_date.isoformat(),
            "return_date": (
                self.return_date.isoformat() if self.return_date else ""
            ),
        }

    @classmethod
    def from_row(cls, row: dict[str, object]) -> "Loan":
        """Create a loan from CSV row data.

        Args:
            row: A dictionary containing loan CSV fields.

        Returns:
            A loan reconstructed from the row.

        Raises:
            ValueError: If the row contains invalid data.
        """
        try:
            return_date = row.get("return_date")
            return cls(
                loan_id=str(row["loan_id"]),
                isbn=str(row["isbn"]),
                member_id=str(row["member_id"]),
                borrow_date=cls._parse_date(
                    row["borrow_date"], "Borrow date"
                ),
                due_date=cls._parse_date(row["due_date"], "Due date"),
                return_date=(
                    cls._parse_date(return_date, "Return date")
                    if return_date not in (None, "")
                    else None
                ),
            )
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError("Invalid loan CSV row.") from error

    def __str__(self) -> str:
        """Return a readable loan description."""
        status = (
            f"returned {self.return_date.isoformat()}"
            if self.return_date
            else f"due {self.due_date.isoformat()}"
        )
        return (
            f"{self.loan_id} | {self.isbn} | {self.member_id} | "
            f"borrowed {self.borrow_date.isoformat()} | {status}"
        )

    @staticmethod
    def _parse_date(value: date | str | datetime, field_name: str) -> date:
        """Parse a date value.

        Args:
            value: A date, datetime, or ISO date string.
            field_name: The field name used in errors.

        Returns:
            A date value.

        Raises:
            ValueError: If the value is not a valid date.
        """
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value
        if isinstance(value, str):
            try:
                return date.fromisoformat(value)
            except ValueError as error:
                raise ValueError(
                    f"{field_name} must use YYYY-MM-DD format."
                ) from error
        raise ValueError(f"{field_name} must be a date.")
