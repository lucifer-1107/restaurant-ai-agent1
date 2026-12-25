from datetime import datetime, date
from app.database import SessionLocal
from app.models import Table, Booking, MenuItem


def _validate_slot(date_str: str, time_str: str, party_size: int):
    """Check the inputs. Return an error message, or None if all is fine."""
    try:
        booking_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return "Date must be in YYYY-MM-DD format, for example 2026-12-31."
    try:
        datetime.strptime(time_str, "%H:%M")
    except ValueError:
        return "Time must be in 24-hour HH:MM format, for example 19:00."
    if booking_date < date.today():
        return "That date is in the past."
    if party_size < 1:
        return "Party size must be at least 1."
    return None


def _find_free_tables(db, date_str: str, time_str: str, party_size: int):
    """Return tables that fit the party and are not booked at that date and time."""
    booked_ids = [
        b.table_id
        for b in db.query(Booking).filter(
            Booking.date == date_str,
            Booking.time == time_str,
            Booking.status == "confirmed",
        )
    ]
    query = db.query(Table).filter(Table.seats >= party_size)
    if booked_ids:
        query = query.filter(~Table.id.in_(booked_ids))
    return query.order_by(Table.seats).all()


def check_availability(date: str, time: str, party_size: int) -> dict:
    """Check whether the restaurant has a free table.

    Use this when a customer asks if a table is available, before booking.

    Args:
        date: The date in YYYY-MM-DD format, for example 2026-12-31.
        time: The time in 24-hour HH:MM format, for example 19:00.
        party_size: How many people will dine.
    """
    error = _validate_slot(date, time, party_size)
    if error:
        return {"success": False, "error": error}

    db = SessionLocal()
    try:
        free = _find_free_tables(db, date, time, party_size)
        if not free:
            return {
                "success": True,
                "available": False,
                "message": f"No table for {party_size} is free on {date} at {time}.",
            }
        return {
            "success": True,
            "available": True,
            "tables": [{"name": t.name, "seats": t.seats} for t in free],
            "message": f"{len(free)} table(s) free on {date} at {time}.",
        }
    finally:
        db.close()


def book_table(customer_name: str, date: str, time: str, party_size: int) -> dict:
    """Book a table for a customer.

    Use this only after the customer has given their name, date, time and
    party size, and has confirmed they want to book.

    Args:
        customer_name: The name the booking is under.
        date: The date in YYYY-MM-DD format, for example 2026-12-31.
        time: The time in 24-hour HH:MM format, for example 19:00.
        party_size: How many people will dine.
    """
    if not customer_name.strip():
        return {"success": False, "error": "Customer name is required."}
    error = _validate_slot(date, time, party_size)
    if error:
        return {"success": False, "error": error}

    db = SessionLocal()
    try:
        free = _find_free_tables(db, date, time, party_size)
        if not free:
            return {
                "success": False,
                "error": f"No table for {party_size} is free on {date} at {time}.",
            }
        table = free[0]  # the smallest table that fits
        booking = Booking(
            table_id=table.id,
            customer_name=customer_name.strip(),
            party_size=party_size,
            date=date,
            time=time,
        )
        db.add(booking)
        db.commit()
        return {
            "success": True,
            "booking_id": booking.id,
            "table": table.name,
            "message": f"Booked table {table.name} for {party_size} on {date} at {time} under {customer_name}.",
        }
    finally:
        db.close()


def get_menu_info(search: str = "", category: str = "", vegetarian_only: bool = False) -> dict:
    """Look up dishes on the menu with their prices.

    Use this for any question about food, drinks, prices or vegetarian options.

    Args:
        search: A word to look for in dish names or descriptions, for example "paneer".
        category: One of starter, main, dessert or drink. Leave empty for all.
        vegetarian_only: Set to true to show only vegetarian dishes.
    """
    db = SessionLocal()
    try:
        query = db.query(MenuItem)
        if category:
            query = query.filter(MenuItem.category == category.lower())
        if vegetarian_only:
            query = query.filter(MenuItem.is_vegetarian.is_(True))
        if search:
            like = f"%{search}%"
            query = query.filter(MenuItem.name.ilike(like) | MenuItem.description.ilike(like))
        items = query.all()
        return {
            "success": True,
            "count": len(items),
            "items": [
                {
                    "name": i.name,
                    "description": i.description,
                    "price_inr": i.price,
                    "category": i.category,
                    "vegetarian": i.is_vegetarian,
                }
                for i in items
            ],
        }
    finally:
        db.close()


def handoff_to_human(reason: str) -> dict:
    """Pass the conversation to a human staff member.

    Use this for complaints, refunds, allergies or medical questions, large
    group or event requests, anything not covered by the other tools, or
    whenever you are unsure.

    Args:
        reason: A short note for the staff member explaining why.
    """
    return {
        "success": True,
        "status": "handed_off",
        "reason": reason,
        "message": "A staff member will contact the customer shortly.",
    }