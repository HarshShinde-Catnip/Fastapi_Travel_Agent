from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import uuid

app = FastAPI(title="Users API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory database
users_db = {}

# --- Schemas ---
class UserCreate(BaseModel):
    name: str
    email: str
    age: Optional[int] = None

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    age: Optional[int] = None

class User(BaseModel):
    id: str
    name: str
    email: str
    age: Optional[int] = None

# --- Routes ---
@app.post("/users/", response_model=User, summary="Create User", tags=["default"])
def create_user(user: UserCreate):
    user_id = str(uuid.uuid4())
    new_user = User(id=user_id, **user.model_dump())
    users_db[user_id] = new_user
    return new_user

@app.get("/users/{user_id}", response_model=User, summary="Get User", tags=["default"])
def get_user(user_id: str):
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.put("/users/{user_id}", response_model=User, summary="Update User", tags=["default"])
def update_user(user_id: str, updates: UserUpdate):
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    updated_data = user.model_dump()
    for key, val in updates.model_dump(exclude_none=True).items():
        updated_data[key] = val
    updated_user = User(**updated_data)
    users_db[user_id] = updated_user
    return updated_user

@app.delete("/users/{user_id}", summary="Delete User", tags=["default"])
def delete_user(user_id: str):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    del users_db[user_id]
    return {"message": f"User {user_id} deleted successfully"}