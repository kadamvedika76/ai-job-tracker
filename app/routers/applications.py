from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas, oauth2
from ..database import get_db

router = APIRouter(prefix="/applications", tags=["Applications"])

@router.post("/", response_model=schemas.ApplicationOut)
def create(app: schemas.ApplicationCreate, db: Session = Depends(get_db), current_user=Depends(oauth2.get_current_user)):
    new_app = models.Application(**app.model_dump(), owner_id=current_user.id)
    db.add(new_app)
    db.commit()
    db.refresh(new_app)
    return new_app

@router.get("/", response_model=List[schemas.ApplicationOut])
def get_all(db: Session = Depends(get_db), current_user=Depends(oauth2.get_current_user)):
    return db.query(models.Application).filter(models.Application.owner_id == current_user.id).all()

@router.patch("/{id}", response_model=schemas.ApplicationOut)
def update(id: int, updated: schemas.ApplicationUpdate, db: Session = Depends(get_db), current_user=Depends(oauth2.get_current_user)):
    app = db.query(models.Application).filter(models.Application.id == id, models.Application.owner_id == current_user.id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Not found")
    for k, v in updated.model_dump(exclude_unset=True).items():
        setattr(app, k, v)
    db.commit()
    db.refresh(app)
    return app

@router.delete("/{id}")
def delete(id: int, db: Session = Depends(get_db), current_user=Depends(oauth2.get_current_user)):
    app = db.query(models.Application).filter(models.Application.id == id, models.Application.owner_id == current_user.id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Not found")
    db.delete(app)
    db.commit()
    return {"message": "Deleted"}

@router.get("/stats")
def stats(db: Session = Depends(get_db), current_user=Depends(oauth2.get_current_user)):
    apps = db.query(models.Application).filter(models.Application.owner_id == current_user.id).all()
    total = len(apps)
    by_status = {}
    for a in apps:
        by_status[a.status] = by_status.get(a.status, 0) + 1
    return {"total": total, "by_status": by_status}