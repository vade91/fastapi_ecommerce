from fastapi import FastAPI, Body, status, HTTPException

app = FastAPI()

quotes_db = {0: "FastAPI lets you build APIs fast with type hints",
             1: "Auto docs at /docs and /redoc with OpenAPI",
             2: "Pydantic validates your data",
             3: "Depends gives clean Dependency Injection",
             4: "Use async def and await for concurrency"}


# Напишите здесь своё решение.
@app.put("/quotes/{quote_id}")
def update_quote(quote_id: int, quote_txt: Body(...)) -> str:
    if quote_id not in quotes_db:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quote not found")

    quotes_db[quote_id] = quote_txt
    return "Quote updated!"