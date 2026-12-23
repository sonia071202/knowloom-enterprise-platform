from datetime import datetime,timedelta,timezone
from jose import jwt,JWTError
from pwdlib import PasswordHash
from fastapi import Depends,HTTPException,status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.models import User
password_hash=PasswordHash.recommended()
oauth2_scheme=OAuth2PasswordBearer(tokenUrl="/api/auth/login")
def hash_password(password): return password_hash.hash(password)
def verify_password(password,hashed): return password_hash.verify(password,hashed)
def create_access_token(user_id):
    exp=datetime.now(timezone.utc)+timedelta(minutes=settings.access_token_minutes)
    return jwt.encode({"sub":str(user_id),"exp":exp},settings.jwt_secret,algorithm=settings.jwt_algorithm)
def get_current_user(token:str=Depends(oauth2_scheme),db:Session=Depends(get_db)):
    error=HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Invalid or expired login token")
    try:
        payload=jwt.decode(token,settings.jwt_secret,algorithms=[settings.jwt_algorithm])
        user_id=int(payload.get("sub",""))
    except (JWTError,ValueError,TypeError): raise error
    user=db.get(User,user_id)
    if not user: raise error
    return user
