from contextlib import asynccontextmanager
from pathlib import Path
import json,uuid
from fastapi import Depends,FastAPI,File,HTTPException,UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.config import settings
from app.database import Base,engine,get_db
from app.models import ChatMessage,Document,User
from app.schemas import AskIn,AskOut,Credentials,DocumentOut,TokenOut,UserOut
from app.security import create_access_token,get_current_user,hash_password,verify_password
from app.rag import answer_question,index_document,remove_document_chunks
@asynccontextmanager
async def lifespan(app):
    Path(settings.uploads_dir).mkdir(parents=True,exist_ok=True)
    Base.metadata.create_all(bind=engine)
    yield
app=FastAPI(title="KnowLoom API",version="0.1.0",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=settings.allowed_origins,allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
@app.get("/health")
def health(): return {"status":"ok","service":"knowloom-api"}
@app.post("/api/auth/register",response_model=TokenOut,status_code=201)
def register(payload:Credentials,db:Session=Depends(get_db)):
    if len(payload.password)<10: raise HTTPException(400,"Password must contain at least 10 characters.")
    if db.scalar(select(User).where(User.email==payload.email.lower())): raise HTTPException(409,"An account with this email already exists.")
    user=User(email=payload.email.lower(),password_hash=hash_password(payload.password));db.add(user);db.commit();db.refresh(user)
    return {"access_token":create_access_token(user.id),"user":user}
@app.post("/api/auth/login",response_model=TokenOut)
def login(payload:Credentials,db:Session=Depends(get_db)):
    user=db.scalar(select(User).where(User.email==payload.email.lower()))
    if not user or not verify_password(payload.password,user.password_hash): raise HTTPException(401,"Incorrect email or password.")
    return {"access_token":create_access_token(user.id),"user":user}
@app.get("/api/auth/me",response_model=UserOut)
def me(user:User=Depends(get_current_user)): return user
@app.get("/api/documents",response_model=list[DocumentOut])
def list_documents(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    return list(db.scalars(select(Document).where(Document.owner_id==user.id).order_by(Document.created_at.desc())))
@app.post("/api/documents",response_model=DocumentOut,status_code=201)
async def upload_document(file:UploadFile=File(...),db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    suffix=Path(file.filename or "").suffix.lower()
    if suffix not in {".pdf",".docx",".txt"}: raise HTTPException(415,"Upload a PDF, DOCX or TXT file.")
    data=await file.read(settings.max_upload_mb*1024*1024+1)
    if len(data)>settings.max_upload_mb*1024*1024: raise HTTPException(413,f"File exceeds {settings.max_upload_mb} MB.")
    name=Path(file.filename or f"document{suffix}").name
    doc=Document(owner_id=user.id,filename=name,content_type=file.content_type or "application/octet-stream")
    db.add(doc);db.commit();db.refresh(doc)
    path=Path(settings.uploads_dir)/f"{user.id}_{doc.id}_{uuid.uuid4().hex}{suffix}"
    try:
        path.write_bytes(data);doc.chunk_count=index_document(user.id,doc.id,name,path,suffix);db.commit();db.refresh(doc)
    except Exception as exc:
        db.delete(doc);db.commit();path.unlink(missing_ok=True)
        raise HTTPException(422,f"Document could not be indexed: {exc}") from exc
    return doc
@app.delete("/api/documents/{document_id}",status_code=204)
def delete_document(document_id:int,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    doc=db.scalar(select(Document).where(Document.id==document_id,Document.owner_id==user.id))
    if not doc: raise HTTPException(404,"Document not found.")
    remove_document_chunks(user.id,doc.id);db.delete(doc);db.commit()
@app.post("/api/chat/ask",response_model=AskOut)
def ask(payload:AskIn,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    question=payload.question.strip()
    if not question: raise HTTPException(400,"Question cannot be empty.")
    if payload.document_ids:
        owned=set(db.scalars(select(Document.id).where(Document.owner_id==user.id,Document.id.in_(payload.document_ids))))
        if owned!=set(payload.document_ids): raise HTTPException(403,"One or more selected documents are not accessible.")
    try: answer,sources=answer_question(user.id,question,payload.document_ids)
    except RuntimeError as exc: raise HTTPException(503,str(exc)) from exc
    except Exception as exc: raise HTTPException(502,f"Question answering failed: {exc}") from exc
    db.add(ChatMessage(user_id=user.id,role="user",content=question));db.add(ChatMessage(user_id=user.id,role="assistant",content=answer,sources_json=json.dumps(sources)));db.commit()
    return {"answer":answer,"sources":sources}
@app.get("/api/chat/history")
def history(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    rows=db.scalars(select(ChatMessage).where(ChatMessage.user_id==user.id).order_by(ChatMessage.created_at.desc()).limit(100))
    return [{"id":r.id,"role":r.role,"content":r.content,"sources":json.loads(r.sources_json),"created_at":r.created_at} for r in reversed(list(rows))]
