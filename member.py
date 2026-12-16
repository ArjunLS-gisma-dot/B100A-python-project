"""Define the library member model."""

import math

class Member:
    """Represent one registered library member."""

    def __init__(
        self, 
        member_id: str, 
        name: str, 
        email: str, 
        fines: float = 0.0
    ) -> None:
        """Initialize a member.

        Args:
            member_id: The member's unique identifier.
            name: The member's name.
            email: The member's email address.
            fines: The member's outstanding fine balance.

        Raises:
            ValueError: If a required field or fine balance is invalid.
        """
        if not isinstance(member_id, str) or not member_id.strip():
            raise ValueError("Member ID must not be empty.")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Member name must not be empty.")
        if not isinstance(email, str) or not email.strip():
            raise ValueError("Email must not be empty.")
        if isinstance(fines, bool):
            raise ValueError("Fines must be a number.")
        try:
            fine_balance = float(fines)
        except (TypeError, ValueError) as error:
            raise ValueError("Fines must be a number.") from error
        if math.isnan(fine_balance) or fine_balance < 0:
            raise ValueError("Fines cannot be negative.")

        self.member_id = member_id.strip()
        self.name = name.strip()
        self.email = email.strip()
        self.fines = fine_balance

    def add_fine(self, amount: float) -> None:
        """Add an amount to the member's fine balance.

        Args:
            amount: The positive fine amount to add.

        Raises:
            ValueError: If the amount is not positive.
        """
        if isinstance(amount, bool):
            raise ValueError("Fine amount must be positive.")
        try:
            fine_amount = float(amount)
        except (TypeError, ValueError) as error:
            raise ValueError("Fine amount must be positive.") from error
        if math.isnan(fine_amount) or fine_amount <= 0:
            raise ValueError("Fine amount must be positive.")
        self.fines += fine_amount

    def pay_fine(self, amount: float) -> None:
        """Reduce the member's fine balance.

        Args:
            amount: The positive payment amount.

        Raises:
            ValueError: If the payment is invalid or exceeds the balance.
        """
        if isinstance(amount, bool):
            raise ValueError("Payment amount must be positive.")
        try:
            payment = float(amount)
        except (TypeError, ValueError) as error:
            raise ValueError("Payment amount must be positive.") from error
        if math.isnan(payment) or payment <= 0:
            raise ValueError("Payment amount must be positive.")
        if payment > self.fines:
            raise ValueError("Payment exceeds the outstanding fine balance.")
        self.fines -= payment

    def has_fines(self) -> bool:
        """Return whether the member has an outstanding fine."""
        return self.fines > 0

    def to_row(self) -> dict[str, object]:
        """Return the member's CSV row data."""
        return {
            "member_id": self.member_id,
            "name": self.name,
            "email": self.email,
            "fines": self.fines,
        }

    @classmethod
    def from_row(cls, row: dict[str, object]) -> "Member":
        """Create a member from CSV row data.

        Args:
            row: A dictionary containing member CSV fields.

        Returns:
            A member reconstructed from the row.

        Raises:
            ValueError: If the row contains invalid data.
        """
        try:
            return cls(
                member_id=str(row["member_id"]),
                name=str(row["name"]),
                email=str(row["email"]),
                fines=float(row["fines"]),
            )
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError("Invalid member CSV row.") from error

    def __str__(self) -> str:
        """Return a readable member description."""
        return (
            f"{self.member_id} | {self.name} | {self.email} | "
            f"fines: {self.fines:.2f}"
        )
