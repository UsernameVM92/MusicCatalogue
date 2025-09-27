from pydantic import BaseModel, EmailStr
from typing import List


class ReviewBase(BaseModel):
    reviewer: str
    rating: int
    comment: str


class ReviewCreate(ReviewBase):
    pass


class Review(ReviewBase):
    id: int
    album_id: int

    class Config:
        from_attributes = True


class AlbumBase(BaseModel):
    title: str
    year: int
    genre: str


class AlbumCreate(AlbumBase):
    artist_id: int


class Album(AlbumBase):
    id: int
    artist_id: int
    reviews: List[Review] = []

    class Config:
        from_attributes = True


class ArtistBase(BaseModel):
    name: str
    genre: str


class ArtistCreate(ArtistBase):
    pass


class Artist(ArtistBase):
    id: int
    albums: List[Album] = []

    class Config:
        from_attributes = True


class UserBase(BaseModel):
    username: str


class UserCreate(UserBase):
    email: EmailStr
    password: str


class User(UserBase):
    id: int
    email: EmailStr
    albums: List[Album] = []

    class Config:
        from_attributes = True
