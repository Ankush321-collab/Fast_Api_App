import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models import Product
from Database import product_collection

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React app origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def greet():
    return {"message": "Server is running on port 8000"}

@app.get("/products")
async def get_all_products():
    products = []
    async for product in product_collection.find():
        product["_id"] = str(product["_id"])
        products.append(product)
    return products

@app.get("/productsbyid/{id}")
async def get_by_id(id: int):
    product = await product_collection.find_one({"id": id})
    if product:
        product["_id"] = str(product["_id"])
        return product
    raise HTTPException(status_code=404, detail="Product not found")

@app.post("/addproducts")
async def add_product(product: Product):
    data = product.dict()
    data["id"] = int(data["id"])
    result = await product_collection.insert_one(data)
    return {"message": "Product added successfully", "id": data["id"]}

@app.put("/updateproducts/{id}")
async def update_product(id: int, update_product: Product):
    result = await product_collection.update_one(
        {"id": id}, {"$set": update_product.dict()}
    )
    if result.matched_count:
        return {"message": "Product updated successfully"}
    raise HTTPException(status_code=404, detail="Product not found")

@app.delete("/deleteproduct/{id}")
async def delete_product(id: int):
    result = await product_collection.delete_one({"id": id})
    if result.deleted_count:
        return {"message": "Product deleted successfully"}
    raise HTTPException(status_code=404, detail="Product not found")

if __name__ == "__main__":
    uvicorn.run("main:app", host="localhost", port=8000, reload=True)
