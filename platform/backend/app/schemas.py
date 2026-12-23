from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict
class Credentials(BaseModel):
    email: EmailStr
    password: str
class UserOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int
    email:str
class TokenOut(BaseModel):
    access_token:str
    token_type:str="bearer"
    user:UserOut
class DocumentOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int
    filename:str
    content_type:str
    chunk_count:int
    created_at:datetime
class AskIn(BaseModel):
    question:str
    document_ids:list[int]|None=None
class SourceOut(BaseModel):
    document_id:int
    filename:str
    page:int|None=None
    excerpt:str
    score:float|None=None
class AskOut(BaseModel):
    answer:str
    sources:list[SourceOut]
