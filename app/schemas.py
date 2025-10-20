from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import Optional


class CategoryCreate(BaseModel):
    """
    Модель для создания и обновления категории.
    Используется в POST и PUT запросах.
    """
    name: str = Field(..., min_length=3, max_length=50,
                      description="Название категории (3-50 символов)")
    parent_id: Optional[int] = Field(None, description="ID родительской категории, если есть")


class Category(BaseModel):
    """
    Модель для ответа с данными категории.
    Используется в GET-запросах.
    """
    id: int = Field(..., description="Уникальный идентификатор категории")
    name: str = Field(..., description="Название категории")
    parent_id: Optional[int] = Field(None, description="ID родительской категории, если есть")
    is_active: bool = Field(..., description="Активна ли категория")

    model_config = ConfigDict(from_attributes=True)


class ProductCreate(BaseModel):
    """
    Модель для создания и обновления продукта.
    Используется в POST и PUT запросах.
    """
    name: str = Field(..., min_length=3, max_length=50,
                      description="Название продукта (3-50 символов)")
    description: Optional[str] = Field(None, max_length=256, description="Описание категории")
    price: float = Field(..., gt=0, description="Цена товара")
    image_url: Optional[str] = Field(None, description="Изображение товара")
    stock: int = Field(..., gt=0, description="Количество товара на складе")
    category_id: int = Field(..., description="Id категории товара")

class Product(BaseModel):
    """
    Модель для ответа с данными продукта.
    Используется в GET-запросах.
    """
    id: int = Field(..., description="Уникальный идентификатор товара")
    name: str
    description: Optional[str] = Field(None, description="Описание товара")
    price: float = Field(..., description="Цена товара")
    image_url: Optional[str] = Field(None, description="Изображение товара")
    stock: int = Field(..., description="Кол-во товара на складе")
    is_active: bool = Field(..., description="Активен ли товар")
    category_id: int = Field(..., description="Id категории товара")
    # category: Category = Field(..., description="Id категории товара")

    model_config = ConfigDict(from_attributes=True)

class UserCreate(BaseModel):
    email: EmailStr = Field(description="Email пользователя")
    password: str = Field(min_length=8, description="Пароль (минимум 8 символов)")
    role: str = Field(default="buyer", pattern="^(buyer|seller|admin)$", description="Роль: 'buyer' или 'seller'")


class User(BaseModel):
    id: int
    email: EmailStr
    is_active: bool
    role: str
    model_config = ConfigDict(from_attributes=True)

class ReviewCreate(BaseModel):
    product_id: int = Field(..., description="Id товара")
    comment: str = Field(None, description="Текст комментария")
    grade: int = Field(..., ge=1, le=5)

class Review(BaseModel):
    id: int
    user_id: int
    product_id: int
    comment: str
    comment_date: datetime
    grade: int
    is_active: bool
    model_config = ConfigDict(from_attributes=True)