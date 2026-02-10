from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
import models, schemas, auth, database, crud
from database import get_db, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Auto Salon")


@app.post("/cars", response_model=schemas.CarResponse)
def create_car(car: schemas.CarCreate, db: Session = Depends(get_db)):
    return crud.create_car(db, car)

@app.get("/cars", response_model=list[schemas.CarResponse])
def read_cars(db: Session = Depends(get_db)):
    return crud.get_cars(db)

@app.get("/cars/{car_id}", response_model=schemas.CarResponse)
def read_car(car_id: int, db: Session = Depends(get_db)):
    car = crud.get_car_by_id(db, car_id)
    if not car:
        raise HTTPException(status_code=404, detail="Car not found")
    return car

@app.patch("/cars/{car_id}", response_model=schemas.CarResponse)
def update_car(car_id: int, car: schemas.CarUpdate, db: Session = Depends(get_db)):
    updated = crud.update_car(db, car_id, car)
    if not updated:
        raise HTTPException(status_code=404, detail="Not found.")
    return updated

@app.delete("/cars/{car_id}")
def delete_car(car_id: int, db: Session = Depends(get_db)):
    deleted = crud.delete_car(db, car_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Not found.")
    return {"detail": "Successfully deleted"}


@app.post("/signup")
def signup(user_data: schemas.UserSignup, db: Session = Depends(get_db)):
    existing_user = db.query(models.User).filter(models.User.username == user_data.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username band")

    new_user = models.User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=auth.hash_password(user_data.password)
    )
    db.add(new_user)
    db.commit()
    return {"message": "Muvaffaqiyatli ro'yxatdan o'tdingiz"}

@app.post("/login", response_model=schemas.Token)
def login(form_data: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Login yoki parol xato")

    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/refresh")
def refresh_token(refresh_token: str):
    try:
        payload = auth.jwt.decode(refresh_token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM])
        username = payload.get("sub")
        new_access = auth.create_access_token(data={"sub": username})
        return {"access_token": new_access, "token_type": "bearer"}
    except:
        raise HTTPException(status_code=401, detail="Yaroqsiz refresh token")

@app.post("/reset-password")
def reset_password(data: schemas.ResetPassword, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == data.username).first()
    if not user or not auth.verify_password(data.old_password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Eski parol noto'g'ri")

    user.hashed_password = auth.hash_password(data.new_password)
    db.commit()
    return {"message": "Parol yangilandi"}

@app.post("/logout")
def logout():
    return {"message": "Tizimdan chiqildi"}