from fastapi import APIRouter, HTTPException, status
from fastapi.params import Depends
from sqlalchemy.orm import Session
from sqlalchemy import select, update

from app.schemas import Product as ProductSchema, ProductCreate
from app.models.categories import Category as CategoryModel
from app.models.products import Product as ProductModel
from app.db_depends import get_db

router = APIRouter(prefix='/products', tags=['products'])


@router.get('/', response_model=list[ProductSchema])
async def all_products(db: Session = Depends(get_db)):
    stmt = select(ProductModel).where(ProductModel.is_active == True)
    return db.scalars(stmt).all()


@router.post('/', response_model=ProductSchema, status_code=status.HTTP_201_CREATED)
async def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    """
    Создаёт новый товар.
    """
    stmt = select(CategoryModel).where(CategoryModel.id == product.category_id)
    product_category = db.scalars(stmt).first()

    if not product_category:
        raise HTTPException(status_code=400, detail="Category not found")

    db_product = ProductModel(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


@router.get('/category/{category_id}', response_model=list[ProductSchema])
async def product_by_category(category_id: int, db: Session = Depends(get_db)):
    stmt = select(CategoryModel).where(CategoryModel.id == category_id)
    is_category = db.scalars(stmt).first()
    if not is_category:
        raise HTTPException(status_code=404, detail="Category not found")

    db_products_stmt = select(ProductModel).where(
        ProductModel.category_id == category_id,
        ProductModel.is_active == True
    )

    return db.scalars(db_products_stmt).all()


@router.get('/products/{product_id}', response_model=ProductSchema)
async def product_detail(product_id: int, db:Session = Depends(get_db)):
    stmt = select(ProductModel).where(
        ProductModel.id == product_id,
        ProductModel.is_active == True,
    )

    result = db.scalars(stmt).first()
    if not result:
        raise HTTPException(status_code=404, detail="Product not found")

    return result

@router.put('/products/{product_id}', response_model=ProductSchema)
async def update_product(
        product_id: int,
        product: ProductCreate,
        db:Session = Depends(get_db),
):

    stmt = select(ProductModel).where(
        ProductModel.id == product_id,
        ProductModel.is_active == True,
    )

    result = db.scalars(stmt).first()
    if not result:
        raise HTTPException(status_code=404, detail="Product not found")

    product_category_stmt = select(CategoryModel).where(
        ProductModel.category_id == product.category_id
    )
    product_category = db.scalars(product_category_stmt).first()

    if not product_category:
        raise HTTPException(status_code=400, detail="Category not found")

    db.execute(
        update(ProductModel)
        .where(ProductModel.id == product_id)
        .values(**product.model_dump())
    )
    db.commit()
    db.refresh(result)
    return result


@router.delete('/products/{product_id}')
async def delete_product(product_id: int, db: Session = Depends(get_db)):
    db_product_stmt = select(ProductModel).where(ProductModel.id == product_id)
    db_product = db.scalars(db_product_stmt).first()

    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")

    db_product.is_active = False
    db.execute(update(ProductModel).where(ProductModel.id == product_id).values(is_active=False))
    db.commit()

    return {"status": "success", "message": "Product marked as inactive"}
