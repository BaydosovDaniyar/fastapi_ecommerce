from decimal import Decimal
from sqlalchemy import String, Boolean, Integer,Float, Numeric,ForeignKey,text
from sqlalchemy.orm import Mapped, mapped_column,relationship

from app.database import Base

class Product(Base):

    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name:Mapped[str] = mapped_column(String(100), nullable=False)
    description:Mapped[str | None] = mapped_column(String(500), nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(10,2), nullable=False)
    image_url: Mapped[str|None] = mapped_column(String(200), nullable=True)
    stock: Mapped[int] = mapped_column(Integer, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    category_id = mapped_column(ForeignKey("categories.id"),nullable=False)
    seller_id = mapped_column(ForeignKey("users.id"),nullable=False)
    rating = mapped_column(Float,default=0.0,server_default=text('0'))

    category:Mapped["Category"] = relationship(back_populates="products")
    seller = relationship("User",back_populates="products")
    reviews:Mapped[list["Review"]] = relationship(back_populates='product')


