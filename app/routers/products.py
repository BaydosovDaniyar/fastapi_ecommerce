from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy import select,update,and_
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.products import Product as ProductModel
from app.models.categories import Category as CategoryModel
from app.models.users import User as UserModel
from app.schemas import Product as ProductSchema, ProductCreate
from app.db_depends import get_db
from app.db_depends import get_async_db
from app.auth import get_current_seller

router = APIRouter(
    prefix="/products",
    tags=['products']
)

@router.get("/",response_model=list[ProductSchema])
async def get_all_products(db:AsyncSession = Depends(get_async_db)):
    """
    Возвращает список всех товаров.
    """

    all_products = await db.scalars(select(ProductModel).where(ProductModel.is_active == True))
    result_all_products = all_products.all()

    return result_all_products



@router.post("/", response_model=ProductSchema,status_code=status.HTTP_201_CREATED)
async def create_product(product:ProductCreate,
                         db:AsyncSession = Depends(get_async_db),
                         current_user:UserModel = Depends(get_current_seller)):

    """
    Создаёт новый товар.
    """
    result = await db.scalars(select(CategoryModel.id).where(CategoryModel.id == product.category_id))
    result_category = result.first()
    if result_category is None:
        raise HTTPException(status_code=404, detail="Category not found")

    new_product = ProductModel(**product.model_dump(), seller_id = current_user.id)
    db.add(new_product)
    await db.commit()
    await db.refresh(new_product)
    return new_product


@router.get("/category/{category_id}",response_model=list[ProductSchema])
async def get_products_by_category(category_id: int, db:AsyncSession = Depends(get_async_db)):
    """
    Возвращает список товаров в указанной категории по её ID.
    """
    check_r = await db.scalars(select(CategoryModel).where(CategoryModel.id == category_id,CategoryModel.is_active == True))
    check_category = check_r.first()

    if check_category is None:
        raise HTTPException(status_code=404, detail='Category not found')

    products_r = await db.scalars(
        select(ProductModel)
        .where(and_(
            ProductModel.category_id == category_id,
            ProductModel.is_active == True
        )
        )
    )
    products_category = products_r.all()
    return products_category



@router.get("/{product_id}", response_model=ProductSchema)
async def get_product(product_id: int, db:AsyncSession = Depends(get_async_db)):
    """
    Возвращает детальную информацию о товаре по его ID.
    """
    pre_r = await db.scalars(select(ProductModel).where(and_(ProductModel.id == product_id,ProductModel.is_active==True)))
    result = pre_r.first()

    if result is None:
        raise HTTPException(status_code=404,detail="Product not found")


    return result



@router.put("/{product_id}",response_model=ProductSchema,status_code=status.HTTP_200_OK)
async def update_product(product_id: int,
                         product:ProductCreate,
                         db:AsyncSession = Depends(get_async_db),
                         current_user:UserModel = Depends(get_current_seller)):
    """
    Обновляет товар по его ID.
    """

    result_p = await db.scalars(
        select(ProductModel).where(and_(ProductModel.id == product_id, ProductModel.is_active == True)))
    result_product = result_p.first()

    if result_product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    if result_product.seller_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only update your own products")

    result_c = await db.scalars(
        select(CategoryModel.id).where(CategoryModel.id == product.category_id)
    )
    result_category = result_c.first()
    if result_category is None:
        raise HTTPException(status_code=404, detail="Category not found")

    await db.execute(
        update(ProductModel)
        .where(ProductModel.id == product_id)
        .values(**product.model_dump())
    )
    await db.commit()
    await db.refresh(result_product)
    return result_product





@router.delete("/{product_id}",response_model=ProductSchema,status_code=status.HTTP_200_OK)
async def delete_product(
        product_id: int,
        db:AsyncSession=Depends(get_async_db),
        current_user:UserModel = Depends(get_current_seller)):
    """
    Удаляет товар по его ID.
    """
    check_p = await db.scalars(select(ProductModel).where(and_(ProductModel.id==product_id,ProductModel.is_active==True)))
    check_product = check_p.first()
    if check_product is None:
        raise HTTPException(status_code=404,detail="Product not found")
    if check_product.seller_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only delete your own products")

    await db.execute(
        update(ProductModel)
        .where(ProductModel.id == product_id)
        .values(is_active = False)
    )
    await db.commit()

    return check_product