"""Run the library command-line menu."""

from library import Library


def main() -> None:
    """Run the library menu until the user exits."""
    library = Library()
    try:
        library.load_data()
    except (OSError, ValueError) as error:
        print(f"Unable to load library data: {error}")
        return

    while True:
        print("\nLibrary System")
        print("1. Add book")
        print("2. Remove book")
        print("3. List books")
        print("4. Register member")
        print("5. Search books")
        print("6. Borrow book")
        print("7. Return book")
        print("8. View overdue loans")
        print("9. View member loans")
        print("10. Pay fines")
        print("0. Exit")

        choice = input("Choose an option: ").strip()
        try:
            if choice == "1":
                add_book(library)
            elif choice == "2":
                remove_book(library)
            elif choice == "3":
                list_books(library)
            elif choice == "4":
                register_member(library)
            elif choice == "5":
                search_books(library)
            elif choice == "6":
                borrow_book(library)
            elif choice == "7":
                return_book(library)
            elif choice == "8":
                view_overdue_loans(library)
            elif choice == "9":
                view_member_loans(library)
            elif choice == "10":
                pay_fines(library)
            elif choice == "0":
                print("Goodbye.")
                break
            else:
                print("Invalid menu option.")
        except (OSError, ValueError) as error:
            print(f"Error: {error}")


def add_book(library: Library) -> None:
    """Add a book from menu input.

    Args:
        library: The library to update.
    """
    isbn = input("ISBN: ").strip()
    title = input("Title: ").strip()
    author = input("Author: ").strip()
    year_text = input("Year: ").strip()
    try:
        year = int(year_text)
    except ValueError as error:
        raise ValueError("Year must be an integer.") from error
    library.add_book(isbn, title, author, year)
    print("Book added.")


def remove_book(library: Library) -> None:
    """Remove a book from menu input.

    Args:
        library: The library to update.
    """
    isbn = input("ISBN: ").strip()
    library.remove_book(isbn)
    print("Book removed.")


def list_books(library: Library) -> None:
    """Print all books.

    Args:
        library: The library to display.
    """
    if not library.books:
        print("No books found.")
        return

    isbn_width = max(4, *(len(book.isbn) for book in library.books))
    title_width = max(5, *(len(book.title) for book in library.books))
    author_width = max(6, *(len(book.author) for book in library.books))
    header = (
        f"{'ISBN':<{isbn_width}}  "
        f"{'Title':<{title_width}}  "
        f"{'Author':<{author_width}}  "
        f"{'Year':<4}  Status"
    )
    print(header)
    print("-" * len(header))
    for book in library.books:
        status = "available" if book.is_available() else "on loan"
        print(
            f"{book.isbn:<{isbn_width}}  "
            f"{book.title:<{title_width}}  "
            f"{book.author:<{author_width}}  "
            f"{book.year:<4}  {status}"
        )


def register_member(library: Library) -> None:
    """Register a member from menu input.

    Args:
        library: The library to update.
    """
    member_id = input("Member ID: ").strip()
    name = input("Name: ").strip()
    email = input("Email: ").strip()
    library.register_member(member_id, name, email)
    print("Member registered.")


def search_books(library: Library) -> None:
    """Search and print books from menu input.

    Args:
        library: The library to search.
    """
    print("Search by: isbn, title, author, or all")
    search_by = input("Field: ").strip().lower()
    query = input("Search text: ").strip()
    matches = library.find_book(query, search_by)
    if not matches:
        print("No matching books found.")
        return
    for book in matches:
        print(book)


def borrow_book(library: Library) -> None:
    """Borrow a book from menu input.

    Args:
        library: The library to update.
    """
    isbn = input("ISBN: ").strip()
    member_id = input("Member ID: ").strip()
    loan = library.borrow_book(isbn, member_id)
    print(f"Book borrowed. Due date: {loan.due_date.isoformat()}")


def return_book(library: Library) -> None:
    """Return a book from menu input.

    Args:
        library: The library to update.
    """
    isbn = input("ISBN: ").strip()
    member_id = input("Member ID: ").strip()
    fine = library.return_book(isbn, member_id)
    print(f"Book returned. Fine: {fine:.2f}")


def view_overdue_loans(library: Library) -> None:
    """Print all overdue loans.

    Args:
        library: The library to display.
    """
    overdue_loans = library.get_overdue_loans()
    if not overdue_loans:
        print("No overdue loans.")
        return
    for loan in overdue_loans:
        print(loan)


def view_member_loans(library: Library) -> None:
    """Print a member's loans and fine balance.

    Args:
        library: The library to display.
    """
    member_id = input("Member ID: ").strip()
    member = next(
        (
            item
            for item in library.members
            if item.member_id == member_id
        ),
        None,
    )
    if member is None:
        raise ValueError(f"Member with ID {member_id} was not found.")
    loans = library.get_member_loans(member_id)
    if not loans:
        print("No loans found.")
    else:
        for loan in loans:
            print(loan)
    print(f"Outstanding fines: {member.fines:.2f}")


def pay_fines(library: Library) -> None:
    """Pay a member's fines from menu input.

    Args:
        library: The library to update.
    """
    member_id = input("Member ID: ").strip()
    member = next(
        (
            item
            for item in library.members
            if item.member_id == member_id
        ),
        None,
    )
    if member is None:
        raise ValueError(f"Member with ID {member_id} was not found.")
    amount_text = input("Payment amount: ").strip()
    try:
        amount = float(amount_text)
    except ValueError as error:
        raise ValueError("Payment amount must be a number.") from error
    member.pay_fine(amount)
    library.save_data()
    print("Payment recorded.")


if __name__ == "__main__":
    main()
