from fastapi import FastAPI
from app.routers import categories, products, users, reviews
import uvicorn

app = FastAPI(echo=True)


@app.get("/")
async def welcome() -> dict:
    return {"message": "My e-commerce app"}

app.include_router(categories.router)
app.include_router(products.router)
app.include_router(users.router)
app.include_router(reviews.router)


if __name__ == '__main__':
    uvicorn.run(app, host="0.0.0.0", port=8000)
