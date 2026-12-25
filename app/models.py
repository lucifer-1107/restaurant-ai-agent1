from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey
from app.database import Base


class Table(Base):
    __tablename__ = "tables"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    seats = Column(Integer, nullable=False)


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True)
    table_id = Column(Integer, ForeignKey("tables.id"), nullable=False)
    customer_name = Column(String, nullable=False)
    party_size = Column(Integer, nullable=False)
    date = Column(String, nullable=False)       # example: "2026-12-31"
    time = Column(String, nullable=False)       # example: "19:00"
    status = Column(String, default="confirmed")


class MenuItem(Base):
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(String)
    price = Column(Float, nullable=False)
    category = Column(String)                   # starter, main, dessert, drink
    is_vegetarian = Column(Boolean, default=False)