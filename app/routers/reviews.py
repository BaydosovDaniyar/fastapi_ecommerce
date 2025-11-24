from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy import select,update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import func

from app.models.reviews import Review as ReviewModel
from app.models.users import User as UserModel
from app.models.products import Product as ProductModel
from app.schemas import Review as ReviewSchema, ReviewCreate
from app.db_depends import get_async_db
from app.auth import get_current_buyer
from app.auth import get_current_admin

from app.routers.products import router as router_product


router = APIRouter(
    prefix="/reviews",
    tags = ['reviews']
)

async def update_product_rating_db(db:AsyncSession, product_id:int):
    result = await db.execute(
        select(func.avg(ReviewModel.grade)).where(
            ReviewModel.product_id == product_id,
            ReviewModel.is_active == True
        )
    )
    avg_rating = result.scalar() or 0.0
    product = await db.get(ProductModel, product_id)
    product.rating = avg_rating
    await db.commit()

@router.post("/",response_model=ReviewSchema,status_code=status.HTTP_201_CREATED)
async def create_review(review:ReviewCreate,
                        db:AsyncSession = Depends(get_async_db),
                        current_user:UserModel = Depends(get_current_buyer)):
    result = await db.scalars(select(ProductModel).where(ProductModel.id == review.product_id,ProductModel.is_active==True))
    product = result.first()
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='Product not found')

    new_review = ReviewModel(**review.model_dump(),user_id=current_user.id)
    db.add(new_review)
    await db.commit()
    await db.refresh(new_review)
    await update_product_rating_db(db,review.product_id)
    return new_review

@router.get("/",response_model=list[ReviewSchema],status_code=status.HTTP_200_OK)
async def get_reviews(db:AsyncSession = Depends(get_async_db)):
    result_reviews = await db.scalars(select(ReviewModel).where(ReviewModel.is_active==True))
    all_reviews = result_reviews.all()

    return all_reviews

@router_product.get("/{product_id}/reviews",response_model=list[ReviewSchema],status_code=status.HTTP_200_OK)
async def get_reviews_product(product_id:int,
                              db:AsyncSession = Depends(get_async_db)):
    check = await db.scalars(select(ProductModel).where(ProductModel.id == product_id, ProductModel.is_active==True))
    check_product = check.first()
    if check_product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Product not found")

    result = await db.scalars(select(ReviewModel).where(ReviewModel.product_id == product_id, ReviewModel.is_active==True))
    all_reviews_product = result.all()

    return all_reviews_product

@router.delete("/{review_id}",status_code=status.HTTP_200_OK)
async def delete_review(review_id:int,
                        db:AsyncSession = Depends(get_async_db),
                        current_user:UserModel = Depends(get_current_admin)):

    check = await db.scalars(select(ReviewModel).where(ReviewModel.id == review_id, ReviewModel.is_active==True))
    review = check.first()
    if review is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Review not found!')

    review.is_active = False
    await db.commit()
    await update_product_rating_db(db,review.product_id)
    return {"message": "Review deleted"}



