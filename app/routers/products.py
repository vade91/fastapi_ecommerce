from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas import Product as ProductSchema, ProductCreate
from app.models.categories import Category as CategoryModel
from app.models.products import Product as ProductModel
from app.db_depends import get_async_db

router = APIRouter(prefix='/products', tags=['products'])


@router.get('/', response_model=list[ProductSchema])
async def all_products(db: AsyncSession = Depends(get_async_db)):
    stmt = select(ProductModel).where(ProductModel.is_active == True)
    result = await db.scalars(stmt)
    return result.all()


@router.post('/', response_model=ProductSchema, status_code=status.HTTP_201_CREATED)
async def create_product(product: ProductCreate, db: AsyncSession = Depends(get_async_db)):
    """
    Создаёт новый товар.
    """
    stmt = select(CategoryModel).where(CategoryModel.id == product.category_id)
    product_category = await db.scalars(stmt)
    product_category = product_category.first()

    if not product_category:
        raise HTTPException(status_code=400, detail="Category not found")

    db_product = ProductModel(**product.model_dump())
    db.add(db_product)
    await db.commit()
    await db.refresh(db_product)
    return db_product


@router.get('/category/{category_id}', response_model=list[ProductSchema])
async def product_by_category(category_id: int, db: AsyncSession = Depends(get_async_db)):
    stmt = select(CategoryModel).where(CategoryModel.id == category_id)
    is_category = await db.scalars(stmt)
    is_category = is_category.first()
    if not is_category:
        raise HTTPException(status_code=404, detail="Category not found")

    db_products_stmt = select(ProductModel).where(
        ProductModel.category_id == category_id,
        ProductModel.is_active == True
    )

    product = await db.scalars(db_products_stmt)
    return product.all()


@router.get('/products/{product_id}', response_model=ProductSchema)
async def product_detail(product_id: int, db:AsyncSession = Depends(get_async_db)):
    stmt = select(ProductModel).where(
        ProductModel.id == product_id,
        ProductModel.is_active == True,
    )

    result = await db.scalars(stmt)
    result = result.first()
    if not result:
        raise HTTPException(status_code=404, detail="Product not found")

    return result

@router.put('/products/{product_id}', response_model=ProductSchema)
async def update_product(
        product_id: int,
        product: ProductCreate,
        db:AsyncSession = Depends(get_async_db),
):

    stmt = select(ProductModel).where(
        ProductModel.id == product_id,
        ProductModel.is_active == True,
    )

    result = await db.scalars(stmt)
    result = result.first()
    if not result:
        raise HTTPException(status_code=404, detail="Product not found")

    product_category_stmt = select(CategoryModel).where(
        ProductModel.category_id == product.category_id
    )
    product_category = await db.scalars(product_category_stmt)
    product_category = product_category.first()

    if not product_category:
        raise HTTPException(status_code=400, detail="Category not found")

    await db.execute(
        update(ProductModel)
        .where(ProductModel.id == product_id)
        .values(**product.model_dump())
    )
    await db.commit()
    await db.refresh(result)
    return result


@router.delete('/products/{product_id}')
async def delete_product(product_id: int, db: AsyncSession = Depends(get_async_db)):
    db_product_stmt = select(ProductModel).where(ProductModel.id == product_id)
    db_product = await db.scalars(db_product_stmt)
    db_product = db_product.first()

    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")

    db_product.is_active = False
    await db.execute(update(ProductModel).where(ProductModel.id == product_id).values(is_active=False))
    await db.commit()

    return {"status": "success", "message": "Product marked as inactive"}
