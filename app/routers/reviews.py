from fastapi import APIRouter, HTTPException, status, Depends, Path
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated

from app.auth import get_current_user
from app.schemas import Review as ReviewSchema, ReviewCreate
from app.models.reviews import Review as ReviewModel
from app.db_depends import get_async_db
from app.models.users import User as UserModel
from app.models.products import Product as ProductModel
from app.helper_funcs import update_product_rating

router = APIRouter(prefix='/reviews', tags=['reviews'])

@router.get('/', response_model=list[ReviewSchema])
async def get_all_reviews(
        db: AsyncSession = Depends(get_async_db)
):
    """
    Получение всех отзывов
    """
    stmt = select(ReviewModel).where(ReviewModel.is_active == True)
    result = await db.scalars(stmt)
    return result.all()

@router.post('/', response_model=ReviewSchema, status_code=status.HTTP_201_CREATED)
async def add_review(
        review: ReviewCreate,
        db: AsyncSession = Depends(get_async_db),
        current_user: UserModel = Depends(get_current_user)
):
    """
    Добавление отзыва. Добавлять отзывы могут только пользователи с
    ролью 'buyer'
    """
    if current_user.role != 'buyer':
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)

    if review.grade not in range(1, 6):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Incorrect grade (must be between 1 and 5)"
        )

    # Проверка, что пользователь не оставлял ранее отзывов к этому продукту
    has_review_stmt = select(ReviewModel).where(
        ReviewModel.user_id == current_user.id,
        ReviewModel.is_active == True,
        ReviewModel.product_id == review.product_id
    )

    db_review = await db.scalars(has_review_stmt)
    if db_review.first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Unable to post more than 1 review to initial product"
        )

    product_stmt = select(ProductModel).where(
        ProductModel.id == review.product_id,
        ProductModel.is_active == True
    )

    product_result = await db.scalars(product_stmt)
    if not product_result.first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    db_review = ReviewModel(
        **review.model_dump(),
        user_id=current_user.id
    )
    db.add(db_review)
    await db.commit()
    await db.refresh(db_review)
    await update_product_rating(db, db_review.product_id)
    return db_review

@router.delete('/{review_id}')
async def delete_review(
        review_id: Annotated[int, Path(..., gt=0)],
        db: AsyncSession = Depends(get_async_db),
        current_user: UserModel = Depends(get_current_user)
):
    """
    Удаление отзыва, осуществляется только пользователями с ролью 'admin'
    """
    if current_user.role != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrator can delete reviews"
        )

    db_review_stmt = select(ReviewModel).where(
        ReviewModel.id == review_id,
        ReviewModel.is_active == True
    )

    db_review = await db.scalars(db_review_stmt)
    db_review_result = db_review.first()
    if not db_review_result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review has not been found or inactive"
        )

    await db.execute(
        update(ReviewModel).where(
            ReviewModel.id == review_id,
            ReviewModel.is_active == True
        ).values(
            is_active=False
        )
    )
    await db.commit()
    await update_product_rating(db, db_review_result.product_id)
    return {"message": "Review deleted"}