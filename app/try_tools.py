from datetime import date, timedelta
from app.tools import check_availability, book_table, get_menu_info, handoff_to_human

day = (date.today() + timedelta(days=1)).isoformat()   # tomorrow

print("1. Availability for 4 people:")
print(check_availability(day, "19:00", 4))

print("\n2. Book a table:")
print(book_table("Rahul", day, "19:00", 4))

print("\n3. Availability again (T3 should now be gone):")
print(check_availability(day, "19:00", 4))

print("\n4. Vegetarian mains:")
print(get_menu_info(category="main", vegetarian_only=True))

print("\n5. Bad date:")
print(check_availability("31-12-2026", "19:00", 4))

print("\n6. Handoff:")
print(handoff_to_human("Customer wants a refund"))