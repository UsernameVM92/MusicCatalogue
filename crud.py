from schemas import Album as AlbumSchema, Review as ReviewSchema
from fastapi import HTTPException, Request, Depends
from typing import List
from sqlalchemy.orm import Session
from schemas import UserCreate
from models import User as UserModel
from passlib.hash import bcrypt
from starlette.status import HTTP_401_UNAUTHORIZED
from database import get_db

music_db: List[AlbumSchema] = []


def create_user(db: Session, user: UserCreate):
    hashed_password = bcrypt.hash(user.password)
    db_user = UserModel(
        username=user.username,
        email=user.email,
        password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_current_user(request: Request, db: Session = Depends(get_db)) -> UserModel:
    print("SESSION:", request.session)
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Не авторизовано")

    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Користувача не знайдено")

    return user


def create_album(album: AlbumSchema) -> AlbumSchema:
    music_db.append(album)
    return album


def list_albums() -> List[AlbumSchema]:
    return music_db


def get_album(album_id: int) -> AlbumSchema:
    for album in music_db:
        if album.id == album_id:
            return album
    raise HTTPException(status_code=404, detail="Альбом не знайдено")


def add_review(album_id: int, review: ReviewSchema) -> AlbumSchema:
    for album in music_db:
        if album.id == album_id:
            album.reviews.append(review)
            return album
    raise HTTPException(status_code=404, detail="Альбом не знайдено")
