import os, hashlib, hmac, base64, time
from jose import jwt, JWTError
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from .database import get_db
from .models import User
SECRET_KEY=os.getenv("SECRET_KEY", "CHANGE_THIS_DEVELOPMENT_SECRET_BEFORE_DEPLOYMENT")
ALGORITHM="HS256"
oauth2_scheme=OAuth2PasswordBearer(tokenUrl="/auth/login")
def hash_password(password:str)->str:
    salt=os.urandom(16); digest=hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 180000)
    return base64.b64encode(salt+digest).decode()
def verify_password(password:str, encoded:str)->bool:
    try:
        raw=base64.b64decode(encoded); salt, expected=raw[:16],raw[16:]
        actual=hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 180000)
        return hmac.compare_digest(actual,expected)
    except Exception: return False
def create_token(user:User, minutes:int=30, token_type="access"):
    now=int(time.time()); return jwt.encode({"sub":str(user.id),"role":user.role,"type":token_type,"iat":now,"exp":now+minutes*60},SECRET_KEY,algorithm=ALGORITHM)
def get_current_user(token:str=Depends(oauth2_scheme), db:Session=Depends(get_db)):
    err=HTTPException(status_code=401,detail="Invalid or expired authentication token",headers={"WWW-Authenticate":"Bearer"})
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        if payload.get("type")!="access": raise err
        uid=int(payload.get("sub"))
    except (JWTError,ValueError,TypeError): raise err
    user=db.get(User,uid)
    if not user or not user.is_active: raise err
    return user
def require_roles(*roles):
    def checker(user:User=Depends(get_current_user)):
        if user.role not in roles: raise HTTPException(403,"Insufficient permissions")
        return user
    return checker
