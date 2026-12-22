"""
FastAPI Web Application Backend for Smart Expense Tracker.
Exposes REST APIs for:
- User Registration, Login, Logout & Session Authentication
- Adding, viewing, and removing transactions (Expenses & Incomes) per user
- Real-time Smart Auto-Categorization
- Financial summaries and category breakdowns for interactive charts
- Budget tracking and threshold alerts
- Serving the modern responsive web frontend
"""

import os
from datetime import datetime
from typing import Optional, Dict, Any
from fastapi import FastAPI, HTTPException, Query, Request, Depends, Cookie
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from pydantic import BaseModel, Field

from database import Database
from categorizer import SmartCategorizer
from analytics import AnalyticsEngine
from exporter import DataExporter

# Initialize Application & Engines
app = FastAPI(title="Smart Expense Tracker API", version="1.1.0")
db = Database()
categorizer = SmartCategorizer(db)
analytics = AnalyticsEngine(db)
exporter = DataExporter(db)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
SESSION_COOKIE_NAME = "session_token"


# --- Request / Response Models ---
class UserRegister(BaseModel):
    full_name: str = Field(..., min_length=2, example="Disha Prajapati")
    email: str = Field(..., min_length=5, example="disha@example.com")
    password: str = Field(..., min_length=6, example="secret123")


class UserLogin(BaseModel):
    email: str = Field(..., example="disha@example.com")
    password: str = Field(..., example="secret123")


class TransactionCreate(BaseModel):
    date: str = Field(..., example="2026-10-29")
    type: str = Field(..., example="expense")  # 'expense' or 'income'
    category: str = Field(..., example="Food & Dining")
    amount: float = Field(..., gt=0, example=450.0)
    description: str = Field(..., example="Zomato Dinner Biryani")
    payment_method: str = Field(default="UPI", example="UPI")
    notes: Optional[str] = Field(default="", example="")


class BudgetCreate(BaseModel):
    category: str
    month: str
    limit: float


# --- Auth Dependencies ---
def get_optional_user(session_token: Optional[str] = Cookie(default=None)) -> Optional[Dict[str, Any]]:
    return db.get_user_by_session(session_token)


def get_current_user(session_token: Optional[str] = Cookie(default=None)) -> Dict[str, Any]:
    user = db.get_user_by_session(session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated. Please login first.")
    return user


def _read_template(filename: str) -> str:
    html_path = os.path.join(TEMPLATES_DIR, filename)
    if not os.path.exists(html_path):
        raise HTTPException(status_code=404, detail=f"Frontend template {filename} not found.")
    with open(html_path, "r", encoding="utf-8") as f:
        return f.read()


# --- Page Routes ---

@app.get("/", response_class=HTMLResponse)
async def serve_home(user: Optional[Dict[str, Any]] = Depends(get_optional_user)):
    """Serves the main responsive web dashboard HTML page, or redirects to /login."""
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    return HTMLResponse(content=_read_template("index.html"))


@app.get("/login", response_class=HTMLResponse)
async def serve_login(user: Optional[Dict[str, Any]] = Depends(get_optional_user)):
    """Serves the login page (redirects to / if already logged in)."""
    if user:
        return RedirectResponse(url="/", status_code=302)
    return HTMLResponse(content=_read_template("login.html"))


@app.get("/register", response_class=HTMLResponse)
async def serve_register(user: Optional[Dict[str, Any]] = Depends(get_optional_user)):
    """Serves the registration page (redirects to / if already logged in)."""
    if user:
        return RedirectResponse(url="/", status_code=302)
    return HTMLResponse(content=_read_template("register.html"))


# --- Auth API Routes ---

@app.post("/api/register")
async def register(payload: UserRegister):
    """Registers a new user account and logs them in."""
    if "@" not in payload.email or "." not in payload.email:
        return JSONResponse(status_code=400, content={"success": False, "error": "Please enter a valid email address."})

    try:
        user = db.register_user(payload.full_name, payload.email, payload.password)
        token = db.create_session(user["id"])
        response = JSONResponse(content={"success": True, "user": user, "message": "Registration successful!"})
        response.set_cookie(
            key=SESSION_COOKIE_NAME,
            value=token,
            httponly=True,
            samesite="lax",
            max_age=7 * 24 * 60 * 60
        )
        return response
    except ValueError as ve:
        return JSONResponse(status_code=400, content={"success": False, "error": str(ve)})
    except Exception as e:
        return JSONResponse(status_code=500, content={"success": False, "error": str(e)})


@app.post("/api/login")
async def login(payload: UserLogin):
    """Authenticates an existing user and sets a session cookie."""
    user = db.authenticate_user(payload.email, payload.password)
    if not user:
        return JSONResponse(status_code=401, content={"success": False, "error": "Invalid email or password."})

    token = db.create_session(user["id"])
    response = JSONResponse(content={"success": True, "user": user, "message": "Login successful!"})
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        max_age=7 * 24 * 60 * 60
    )
    return response


@app.post("/api/logout")
async def logout(session_token: Optional[str] = Cookie(default=None)):
    """Logs out the current user and clears the session cookie."""
    db.delete_session(session_token)
    response = JSONResponse(content={"success": True, "message": "Logged out successfully."})
    response.delete_cookie(key=SESSION_COOKIE_NAME)
    return response


@app.get("/api/me")
async def get_me(user: Dict[str, Any] = Depends(get_current_user)):
    """Returns currently logged-in user details."""
    return {"success": True, "user": user}


# --- Protected Expense Tracker API Routes ---

@app.get("/api/summary")
async def get_summary(month: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    """Returns monthly income, expense, net savings, and savings rate."""
    m = month or datetime.now().strftime("%Y-%m")
    return analytics.get_monthly_summary(m, user_id=user["id"])


@app.get("/api/categories")
async def get_categories(type: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    """Returns list of categories (optionally filtered by type)."""
    return db.get_categories(cat_type=type)


@app.get("/api/transactions")
async def get_transactions(
    month: Optional[str] = None,
    type: Optional[str] = None,
    search: Optional[str] = None,
    user: Dict[str, Any] = Depends(get_current_user)
):
    """Fetches transactions filtered by month, type, or search keyword."""
    m = month or datetime.now().strftime("%Y-%m")
    t = None if (not type or type == "All") else type
    s = search.strip() if search else None
    return db.get_transactions(month_year=m, trans_type=t, search_query=s, user_id=user["id"])


@app.post("/api/transactions")
async def add_transaction(tx: TransactionCreate, user: Dict[str, Any] = Depends(get_current_user)):
    """Adds a new expense or income transaction."""
    try:
        new_id = db.add_transaction(
            date=tx.date,
            trans_type=tx.type,
            category_name=tx.category,
            amount=tx.amount,
            description=tx.description,
            payment_method=tx.payment_method,
            notes=tx.notes or "",
            user_id=user["id"]
        )
        return {"success": True, "id": new_id, "message": "Transaction added successfully"}
    except Exception as e:
        return JSONResponse(status_code=400, content={"success": False, "error": str(e)})


@app.delete("/api/transactions/{tx_id}")
async def delete_transaction(tx_id: int, user: Dict[str, Any] = Depends(get_current_user)):
    """Removes / deletes an expense transaction by ID."""
    success = db.delete_transaction(tx_id, user_id=user["id"])
    if not success:
        raise HTTPException(status_code=404, detail=f"Transaction with ID {tx_id} not found.")
    return {"success": True, "id": tx_id, "message": "Transaction removed successfully"}


@app.get("/api/predict-category")
async def predict_category(
    desc: str = Query(...),
    type: str = Query("expense"),
    user: Dict[str, Any] = Depends(get_current_user)
):
    """Sub-millisecond heuristic auto-categorizer endpoint."""
    category, confidence = categorizer.predict_category(desc, type)
    return {"category": category, "confidence": round(confidence, 2)}


@app.get("/api/category-breakdown")
async def get_category_breakdown(month: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    """Returns breakdown of spending grouped by category for donut chart."""
    m = month or datetime.now().strftime("%Y-%m")
    return analytics.get_category_breakdown(m, trans_type="expense", user_id=user["id"])


@app.get("/api/budgets")
async def get_budgets(month: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    """Returns monthly budget targets vs actual spent and status."""
    m = month or datetime.now().strftime("%Y-%m")
    return db.get_budget_status(m, user_id=user["id"])


@app.post("/api/budgets")
async def set_budget(b: BudgetCreate, user: Dict[str, Any] = Depends(get_current_user)):
    """Sets or updates monthly budget limit for a category."""
    ok = db.set_budget(b.category, b.month, b.limit, user_id=user["id"])
    return {"success": ok}


@app.get("/api/insights")
async def get_insights(month: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    """Returns smart AI financial insights and tips."""
    m = month or datetime.now().strftime("%Y-%m")
    return analytics.generate_smart_insights(m, user_id=user["id"])


if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("🚀 SMART EXPENSE TRACKER - WEB SERVER STARTED!")
    print("👉 Open your browser at: http://127.0.0.1:8000")
    print("="*60 + "\n")
    uvicorn.run("web_app:app", host="127.0.0.1", port=8000, reload=True)
