from sqlalchemy import String,Integer,Boolean,DateTime,ForeignKey
from sqlalchemy.orm import Mapped,mapped_column,relationship
from datetime import datetime

from app.database import Base

class Review(Base):
    __tablename__ = "reviews"

    id:Mapped[int] = mapped_column(Integer,primary_key=True,autoincrement=True)
    user_id = mapped_column(ForeignKey("users.id"),nullable=False)
    product_id = mapped_column(ForeignKey("products.id"),nullable=False)
    comment:Mapped[str|None] = mapped_column(default=None)
    comment_date = mapped_column(DateTime,default=datetime.now)
    grade:Mapped[int] = mapped_column(Integer)
    is_active:Mapped[bool] = mapped_column(default=True)

    user:Mapped["User"] = relationship("User",back_populates="reviews")
    product:Mapped["Product"] = relationship("Product",back_populates="reviews")

