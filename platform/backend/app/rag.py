import uuid
from functools import lru_cache
from pathlib import Path
import chromadb,fitz
from docx import Document as DocxDocument
from google import genai
from sentence_transformers import SentenceTransformer
from app.config import settings
@lru_cache(maxsize=1)
def embedder(): return SentenceTransformer(settings.embedding_model,device="cpu")
@lru_cache(maxsize=1)
def collection():
    client=chromadb.HttpClient(host=settings.chroma_host,port=settings.chroma_port)
    return client.get_or_create_collection("knowloom_chunks",metadata={"hnsw:space":"cosine"})
def extract_pages(path,suffix):
    if suffix==".pdf":
        with fitz.open(path) as pdf: return [(i+1,p.get_text("text")) for i,p in enumerate(pdf)]
    if suffix==".docx":
        doc=DocxDocument(path); return [(None,"\n".join(p.text for p in doc.paragraphs if p.text.strip()))]
    if suffix==".txt": return [(None,path.read_text(encoding="utf-8",errors="replace"))]
    raise ValueError("Supported formats are PDF, DOCX and TXT.")
def make_chunks(pages,size=1100,overlap=180):
    out=[]
    for page,text in pages:
        clean=" ".join(text.split()); start=0
        while start<len(clean):
            piece=clean[start:start+size].strip()
            if piece: out.append((page,piece))
            if start+size>=len(clean): break
            start+=size-overlap
    return out
def index_document(user_id,document_id,filename,path,suffix):
    chunks=make_chunks(extract_pages(path,suffix))
    if not chunks: raise ValueError("No readable text was found in this document.")
    vectors=embedder().encode([x[1] for x in chunks],normalize_embeddings=True).tolist()
    collection().add(ids=[str(uuid.uuid4()) for _ in chunks],embeddings=vectors,documents=[x[1] for x in chunks],
      metadatas=[{"user_id":user_id,"document_id":document_id,"filename":filename,"page":x[0] or 0} for x in chunks])
    return len(chunks)
def remove_document_chunks(user_id,document_id):
    collection().delete(where={"$and":[{"user_id":user_id},{"document_id":document_id}]})
def answer_question(user_id,question,document_ids=None):
    if not settings.gemini_api_key: raise RuntimeError("GEMINI_API_KEY is not configured on the server.")
    where={"user_id":user_id}
    if document_ids: where={"$and":[{"user_id":user_id},{"document_id":{"$in":document_ids}}]}
    qv=embedder().encode([question],normalize_embeddings=True).tolist()[0]
    result=collection().query(query_embeddings=[qv],n_results=5,where=where,include=["documents","metadatas","distances"])
    docs=(result.get("documents") or [[]])[0]; metas=(result.get("metadatas") or [[]])[0]; distances=(result.get("distances") or [[]])[0]
    sources=[{"document_id":int(m["document_id"]),"filename":m["filename"],"page":int(m["page"]) or None,"excerpt":d,"score":round(1-float(s),4)} for d,m,s in zip(docs,metas,distances)]
    if not sources: return "I couldn't find relevant information in your indexed documents.",[]
    context="\n\n".join(f"[Source {i+1}: {s['filename']}, page {s['page'] or 'not available'}]\n{s['excerpt']}" for i,s in enumerate(sources))
    client=genai.Client(api_key=settings.gemini_api_key)
    response=client.models.generate_content(model=settings.gemini_model,contents=f"Answer only from the evidence. If missing, say so. Cite evidence as [Source 1], etc. Do not invent facts or page numbers.\n\nEVIDENCE:\n{context}\n\nQUESTION: {question}")
    return response.text or "The model returned an empty response.",sources
