from app.database import engine, SessionLocal, Base
from app.models import Table, MenuItem, Booking


def seed():
    Base.metadata.create_all(engine)
    db = SessionLocal()

    if db.query(Table).count() == 0:
        tables = [
            Table(name="T1", seats=2),
            Table(name="T2", seats=2),
            Table(name="T3", seats=4),
            Table(name="T4", seats=4),
            Table(name="T5", seats=6),
            Table(name="T6", seats=8),
        ]
        db.add_all(tables)

    if db.query(MenuItem).count() == 0:
        items = [
            MenuItem(name="Paneer Tikka", description="Grilled cottage cheese with spices", price=280, category="starter", is_vegetarian=True),
            MenuItem(name="Chicken Wings", description="Crispy wings with peri-peri sauce", price=320, category="starter", is_vegetarian=False),
            MenuItem(name="Butter Chicken", description="Creamy tomato curry with chicken", price=420, category="main", is_vegetarian=False),
            MenuItem(name="Dal Makhani", description="Slow-cooked black lentils", price=320, category="main", is_vegetarian=True),
            MenuItem(name="Veg Biryani", description="Fragrant rice with vegetables", price=350, category="main", is_vegetarian=True),
            MenuItem(name="Gulab Jamun", description="Warm milk dumplings in syrup", price=150, category="dessert", is_vegetarian=True),
            MenuItem(name="Masala Chai", description="Spiced Indian tea", price=80, category="drink", is_vegetarian=True),
            MenuItem(name="Mango Lassi", description="Sweet yogurt mango drink", price=140, category="drink", is_vegetarian=True),
        ]
        db.add_all(items)

    db.commit()
    print("Tables:", db.query(Table).count())
    print("Menu items:", db.query(MenuItem).count())
    print("Bookings:", db.query(Booking).count())
    db.close()


if __name__ == "__main__":
    seed()