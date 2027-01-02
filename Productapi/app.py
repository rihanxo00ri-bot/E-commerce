from contextlib import asynccontextmanager

from fastapi import APIRouter, Depends, FastAPI, HTTPException, status, Request
from sqlalchemy import text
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
import time
import logging
import uuid

CYAN = "\033[36m"
RESET = "\033[0m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
logger = logging.getLogger("product_api.lifespan")
logger.setLevel(logging.INFO)

if not logger.handlers:
    _handler = logging.StreamHandler()
    _handler.setFormatter(logging.Formatter("%(levelname)s:     [%(name)s] %(message)s"))
    logger.addHandler(_handler)
logger.propagate = False



@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"{CYAN}Product API starting: verifying database connectivity")
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    model.Base.metadata.create_all(bind=engine)
    logger.info(f"{YELLOW}Product API ready: database reachable and tables checked")

    try:
        yield
    finally:
        logger.info("Product API stopping: disposing database engine")
        engine.dispose()
        logger.info("Product API stopped: database pool closed")

app = FastAPI(title="Product API", lifespan=lifespan)
app.include_router(auth_router)

SLOW_THRESHOLD_MS = 500.0
@app.middleware("http")
async def timing_middleware(request:Request,call_next):
    start_time=time.perf_counter()
    response=await call_next(request)
    process_time =time.perf_counter() -start_time

    response.headers['X-Process-Time']=str(process_time)

    return response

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