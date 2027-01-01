from fastapi import APIRouter, Depends, FastAPI, HTTPException, status
from sqlalchemy.orm import Session

from auth.auth import get_current_user, require_roles
from auth.router import router as auth_router
from auth.user import User
from db import model
from db.database import engine, get_db
from Productapi.schemas import (
    ProductCreate,
    ProductListResponse,
    ProductPublicResponse,
    ProductSellerResponse,
    UpdateProduct,
)



model.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Product API")
app.include_router(auth_router)

# Every route on this router requires a valid JWT (customer, seller, or admin)
products_router = APIRouter(
    prefix="/products",
    tags=["products"],
    dependencies=[Depends(get_current_user)],
)
SellerOrAdmin = Depends(require_roles("seller", "admin"))


@products_router.post("", response_model=ProductSellerResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = SellerOrAdmin,
):
    new_product = model.Product(**product.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product


@products_router.get("/{product_id}", response_model=ProductPublicResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(model.Product).filter(model.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not Found")
    return product


@products_router.get("/", response_model=ProductListResponse)
def list_products(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    query = db.query(model.Product).filter(model.Product.is_active.is_(True))
    total = query.count()
    items = query.offset(skip).limit(limit).all()
    return ProductListResponse(items=items, total=total, skip=skip, limit=limit)  # type: ignore[call-arg]


@products_router.patch("/{product_id}", response_model=ProductSellerResponse)
def update_product(
    product_id: int,
    updates: UpdateProduct,
    db: Session = Depends(get_db),
    current_user: User = SellerOrAdmin,
):
    product = db.query(model.Product).filter(model.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not Found")
    for key, value in updates.model_dump(exclude_unset=True).items():
        setattr(product, key, value)
    db.commit()
    db.refresh(product)
    return product


@products_router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = SellerOrAdmin,
):
    product = db.query(model.Product).filter(model.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not Found")
    db.delete(product)
    db.commit()
    return None


app.include_router(products_router)