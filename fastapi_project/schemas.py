from pydantic import BaseModel, EmailStr
from typing import Optional

class CarBase(BaseModel):
    brand: str
    model: str
    year: int
    price: float
    mileage: Optional[int] = None
    color: Optional[str] = None
    fuel_type: str
    transmission: str

class CarCreate(CarBase):
    pass

class CarUpdate(BaseModel):
    brand: Optional[str] = None
    model: Optional[str] = None
    year: Optional[int] = None
    price: Optional[float] = None
    mileage: Optional[int] = None
    color: Optional[str] = None
    fuel_type: Optional[str] = None
    transmission: Optional[str] = None

class CarResponse(CarBase):
    id: int
    is_available: bool
    class Config:
        from_attributes = True

class UserSignup(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    class Config:
        from_attributes = True

class ResetPassword(BaseModel):
    username: str
    old_password: str
    new_password: str