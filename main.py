from fastapi import FastAPI, Request, HTTPException, Form, Depends, status, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
import crud
from schemas import *
from models import User as UserModel
from models import Album as AlbumModel
from models import Review as ReviewModel
from typing import List
from database import init_db, engine, Base, get_db
from starlette.status import HTTP_303_SEE_OTHER
from passlib.context import CryptContext

init_db()

app = FastAPI(title="Музичний каталог із рецензіями", debug=True)
app.add_middleware(SessionMiddleware, secret_key="secret")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

Base.metadata.create_all(bind=engine)


@app.get("/", response_class=HTMLResponse, name="index")
async def index(request: Request):
    is_authorized = "user_email" in request.session
    return templates.TemplateResponse("index.html", {"request": request, "title": "Музичний каталог із рецензіями", "is_authorized": is_authorized})


@app.get("/main", response_class=HTMLResponse, name="main")
async def main(request: Request, db: Session = Depends(get_db)):
    albums = db.query(AlbumModel).order_by(AlbumModel.id.desc()).limit(8).all()
    return templates.TemplateResponse("main.html", {"request": request, "albums": albums, "title": "Головна"})


@app.get("/all_albums", response_class=HTMLResponse)
def all_albums(request: Request, genre: str = Query(default=None), db: Session = Depends(get_db)):
    is_authorized = "user_email" in request.session
    albums = db.query(AlbumModel).all()
    return templates.TemplateResponse("all_albums.html", {"request": request, "albums": albums, "title": "Всі альбоми", "is_authorized": is_authorized})


@app.get("/entrance", response_class=HTMLResponse)
async def entrance(request: Request):
    return templates.TemplateResponse("entrance.html", {"request": request, "title": "Вхід"})


@app.get("/registration", response_class=HTMLResponse)
async def registration(request: Request):
    return templates.TemplateResponse("registration.html", {"request": request, "title": "Реєстрація"})


@app.post("/login")
async def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(UserModel).filter(UserModel.email == email).first()
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    if not user:
        raise HTTPException(status_code=400, detail="Користувача не знайдено")

    if not pwd_context.verify(password, user.password):
        raise HTTPException(status_code=400, detail="Невірний пароль")

    request.session["user_id"] = user.id
    request.session["user_email"] = user.email
    return RedirectResponse(url="/", status_code=HTTP_303_SEE_OTHER)


@app.post("/logout")
async def logout(request: Request):
    request.session.pop("user_email", None)
    return RedirectResponse(url="/", status_code=303)


@app.post("/register")
def register_user(
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)):

    existing_user = db.query(UserModel).filter(UserModel.email == email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Користувач з такою електронною поштою вже існує"
        )

    user_data = UserCreate(username=username, email=email, password=password)
    return crud.create_user(db=db, user=user_data)


@app.post("/albums/", response_model=Album)
def create_album(album: AlbumCreate):
    return crud.create_album(album)


@app.get("/albums/", response_model=List[Album])
def list_albums():
    return crud.music_db


@app.get("/albums/{album_id}", response_model=Album)
def get_album(album_id: int):
    return crud.get_album(album_id)


@app.get("/reviews", response_class=HTMLResponse, name="reviews")
async def reviews(request: Request, db: Session = Depends(get_db)):
    reviews = db.query(ReviewModel).all()
    return templates.TemplateResponse("reviews.html", {"request": request, "reviews": reviews, "title": "Рецензії"})


@app.get("/add_review", response_class=HTMLResponse)
async def add_review(request: Request, album_id: int):
    return templates.TemplateResponse("add_review.html", {"request": request, "album_id": album_id})


@app.post("/new_review", response_class=HTMLResponse, name="new_review")
async def new_review(
    request: Request,
    rating: int = Form(...),
    review_text: str = Form(...),
    album_id: int = Form(...),
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(crud.get_current_user)
):
    new_review = ReviewModel(
        reviewer=current_user.username,
        rating=rating,
        comment=review_text,
        album_id=album_id
    )
    db.add(new_review)
    db.commit()
    return RedirectResponse(url="/reviews", status_code=303)
