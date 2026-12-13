from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Dataset, ChatMessage
from app.schemas import DatasetOut, AskRequest, AskResponse
from app.services.data_service import DATA_DIR, load_dataset, profile_dataframe, chart_data
from app.services.ai_service import answer_question
from app.core.config import settings
import uuid

router = APIRouter()

def get_dataset_or_404(dataset_id: int, db: Session):
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return dataset

@router.get("/health")
def health():
    return {"status": "ok", "service": settings.app_name}

@router.post("/datasets/upload", response_model=DatasetOut)
async def upload_dataset(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a CSV file")
    content = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    if len(content) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"File exceeds {settings.max_upload_mb} MB limit")
    try:
        import pandas as pd
        from io import BytesIO
        df = pd.read_csv(BytesIO(content))
        if df.empty or len(df.columns) == 0:
            raise ValueError("CSV contains no data")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not parse CSV: {exc}")
    safe_name = Path(file.filename).name[:180]
    stored = DATA_DIR / f"{uuid.uuid4().hex}.csv"
    stored.write_bytes(content)
    item = Dataset(name=safe_name, stored_path=str(stored), rows=len(df), columns=len(df.columns))
    db.add(item); db.commit(); db.refresh(item)
    return item

@router.get("/datasets", response_model=list[DatasetOut])
def list_datasets(db: Session = Depends(get_db)):
    return db.query(Dataset).order_by(Dataset.created_at.desc()).all()

@router.get("/datasets/{dataset_id}/profile")
def get_profile(dataset_id: int, db: Session = Depends(get_db)):
    item = get_dataset_or_404(dataset_id, db)
    df = load_dataset(item.stored_path)
    profile = profile_dataframe(df)
    profile["charts"] = chart_data(df)
    return profile

@router.get("/datasets/{dataset_id}/insights")
def get_insights(dataset_id: int, db: Session = Depends(get_db)):
    item = get_dataset_or_404(dataset_id, db)
    profile = profile_dataframe(load_dataset(item.stored_path))
    insights = []
    for col, stats in profile["numeric_stats"].items():
        if stats["mean"] is not None:
            insights.append({"title": f"{col}: average", "detail": f"Mean {stats['mean']:,}; range {stats['min']:,}–{stats['max']:,}.", "type":"metric"})
    missing = [(k,v) for k,v in profile["missing_values"].items() if v]
    if missing:
        insights.append({"title":"Data quality opportunity","detail":", ".join(f"{k}: {v} missing" for k,v in missing[:5]),"type":"quality"})
    if not insights:
        insights.append({"title":"Dataset loaded","detail":f"{profile['row_count']} rows and {profile['column_count']} columns are ready to explore.","type":"overview"})
    return {"insights": insights[:8]}

@router.post("/datasets/{dataset_id}/ask", response_model=AskResponse)
async def ask_dataset(dataset_id: int, payload: AskRequest, db: Session = Depends(get_db)):
    item = get_dataset_or_404(dataset_id, db)
    profile = profile_dataframe(load_dataset(item.stored_path))
    try:
        answer, provider = await answer_question(payload.question, profile)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"AI provider error: {exc}")
    db.add(ChatMessage(dataset_id=dataset_id, role="user", content=payload.question))
    db.add(ChatMessage(dataset_id=dataset_id, role="assistant", content=answer))
    db.commit()
    return {"answer": answer, "provider": provider}

@router.get("/datasets/{dataset_id}/chat")
def get_chat(dataset_id: int, db: Session = Depends(get_db)):
    get_dataset_or_404(dataset_id, db)
    messages = db.query(ChatMessage).filter(ChatMessage.dataset_id == dataset_id).order_by(ChatMessage.created_at.asc()).all()
    return [{"id":m.id,"role":m.role,"content":m.content,"created_at":m.created_at} for m in messages]
