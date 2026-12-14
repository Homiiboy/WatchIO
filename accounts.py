import os, hashlib, secrets, time
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Depends, Header
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, String, Integer, Text, ForeignKey, select, delete
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session
from sqlalchemy.exc import IntegrityError
import json

engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///./watchio.db"), pool_pre_ping=True)
class Base(DeclarativeBase): pass
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    password: Mapped[str] = mapped_column(Text)
    name: Mapped[str] = mapped_column(String(80))
class Token(Base):
    __tablename__ = "tokens"
    digest: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    expires: Mapped[int] = mapped_column(Integer)
class Saved(Base):
    __tablename__ = "saved"
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)
    item_id: Mapped[str] = mapped_column(String(250), primary_key=True)
    payload: Mapped[str] = mapped_column(Text)
class History(Base):
    __tablename__ = "history"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    created: Mapped[str] = mapped_column(String(40))
    payload: Mapped[str] = mapped_column(Text)
def init_db(): Base.metadata.create_all(engine)
router = APIRouter(prefix="/api")
def digest(s): return hashlib.sha256(s.encode()).hexdigest()
def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    return salt + ":" + hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1).hex()
def session_token(db, uid):
    raw = secrets.token_urlsafe(32)
    db.add(Token(digest=digest(raw), user_id=uid, expires=int(time.time())+604800))
    db.commit()
    return raw
def current_user(authorization: str | None = Header(default=None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Bitte anmelden")
    with Session(engine) as db:
        token = db.get(Token, digest(authorization[7:]))
        if not token or token.expires < time.time():
            raise HTTPException(401, "Sitzung abgelaufen")
        return token.user_id
def optional_user(authorization: str | None = Header(default=None)):
    return current_user(authorization) if authorization else None
class Credentials(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=10, max_length=128)
    name: str = Field(default="", max_length=80)
@router.post("/register")
def register(body: Credentials):
    email = body.email.strip().lower()
    if email.count("@") != 1 or any(c.isspace() for c in email):
        raise HTTPException(400, "Ungültige E-Mail")
    with Session(engine) as db:
        user = User(email=email, password=password_hash(body.password), name=body.name.strip() or email.split("@")[0][:80])
        db.add(user)
        try: db.commit()
        except IntegrityError: raise HTTPException(409, "Account existiert bereits")
        return {"token": session_token(db,user.id)}
@router.post("/login")
def login(body: Credentials):
    with Session(engine) as db:
        user = db.scalar(select(User).where(User.email == body.email.strip().lower()))
        if not user or not secrets.compare_digest(user.password, password_hash(body.password,user.password.split(":")[0])):
            raise HTTPException(401, "Anmeldung fehlgeschlagen")
        return {"token": session_token(db,user.id)}
@router.post("/logout")
def logout(authorization: str = Header(), uid: int = Depends(current_user)):
    with Session(engine) as db:
        db.execute(delete(Token).where(Token.digest == digest(authorization[7:])))
        db.commit()
    return {"ok":True}
@router.get("/me")
def me(uid: int = Depends(current_user)):
    with Session(engine) as db:
        u=db.get(User,uid)
        return {"email":u.email,"name":u.name}
@router.get("/watchlist")
def watchlist(uid: int = Depends(current_user)):
    with Session(engine) as db:
        return [json.loads(x.payload) for x in db.scalars(select(Saved).where(Saved.user_id==uid))]
class Item(BaseModel):
    id: str | int
    title: str = Field(max_length=250)
    meta: str = Field(default="",max_length=250)
    poster: str | None = Field(default=None,max_length=500)
    watched: bool = False
    favorite: bool = False
    collection: str = Field(default="",max_length=80)
    description: str | None = Field(default=None,max_length=5000)
@router.put("/watchlist")
def save(item: Item, uid: int = Depends(current_user)):
    key=str(item.id)
    if len(key)>250: raise HTTPException(400,"ID zu lang")
    if item.poster and not item.poster.startswith("https://image.tmdb.org/"): item.poster=None
    with Session(engine) as db:
        db.merge(Saved(user_id=uid,item_id=key,payload=item.model_dump_json()))
        db.commit()
    return {"ok":True}
@router.delete("/watchlist/{item_id:path}")
def remove(item_id: str, uid: int = Depends(current_user)):
    with Session(engine) as db:
        db.execute(delete(Saved).where(Saved.user_id==uid,Saved.item_id==item_id))
        db.commit()
    return {"ok":True}
def record(uid, result):
    if uid is None: return
    with Session(engine) as db:
        db.add(History(user_id=uid,created=datetime.now(timezone.utc).isoformat(),payload=json.dumps(result,ensure_ascii=False)))
        db.commit()
@router.get("/history")
def history(uid: int = Depends(current_user)):
    with Session(engine) as db:
        return [{"id":x.id,"created":x.created,"data":json.loads(x.payload)} for x in db.scalars(select(History).where(History.user_id==uid).order_by(History.id.desc()).limit(50))]
@router.delete("/history")
def clear_history(uid: int = Depends(current_user)):
    with Session(engine) as db:
        db.execute(delete(History).where(History.user_id==uid)); db.commit()
    return {"ok":True}
