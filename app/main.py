from fastapi import FastAPI
from app.database import engine
from app.models import Base
from app.routes.user_routes import router as user_router
from app.routes.group_routes import router as group_router
from app.routes.expense_routes import router as expense_router
from app.routes.balance_routes import router as balance_router

# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Splitwise Clone", version="1.0.0")

# Register routes
app.include_router(user_router)
app.include_router(group_router)
app.include_router(expense_router)
app.include_router(balance_router)
