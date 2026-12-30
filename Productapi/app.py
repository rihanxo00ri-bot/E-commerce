from fastapi import FastAPI,status, HTTPException
from datetime import datetime, timezone

from schemas import (ProductCreate,ProductListResponse,ProductPublicResponse,ProductSellerResponse,UpdateProduct)


db:list[dict] =[]
app = FastAPI(title='Product API')


# Post api
@app.post('/products',
          response_model=ProductSellerResponse,
          status_code=status.HTTP_201_CREATED,
          )
async def createproduct(
    product:ProductCreate
):
    new_product =product.model_dump()
    new_product['id']=len(db)+1
    new_product['created_at']=datetime.now(timezone.utc)
    db.append(new_product)

    return new_product

# get api 
@app.get("/products/{product_id}", response_model=ProductPublicResponse,status_code=status.HTTP_200_OK)
async def get_product(product_id:int):
    for item in db:
        if item['id']==product_id:
            return item
    raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Product not Found'
        )


@app.get(
    "/products/",
    response_model=ProductListResponse,
    status_code=status.HTTP_200_OK,
)
async def list_products(skip: int = 0, limit: int = 10):
    active_items = [item for item in db if item.get("is_active", True)]
    return ProductListResponse(
        items=active_items[skip : skip + limit],
        total=len(active_items),
        skip=skip,
        limit=limit,
    )


# patch api
@app.patch('/products/{product_id}', response_model=ProductSellerResponse, status_code=status.HTTP_200_OK)
async def update_product(product_id:int, updates:UpdateProduct):
    for item in db:
        if item['id']==product_id:
            patch_data=updates.model_dump(exclude_unset=True)
            item.update(patch_data)
            return item

    raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Product not Found'
        )

#delete api
@app.delete("/products/{product_id}",
            status_code=status.HTTP_204_NO_CONTENT,)
async def delete_product(product_id:int):
    for index , item in enumerate(db): 
        if item['id']==product_id:
            db.pop(index) 
            return None

    raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Product not Found'
        )      