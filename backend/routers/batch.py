from uuid import uuid4
from typing import List
import csv
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
import io
from ..schemas import BatchRequest, BatchResponse, BatchStatusResponse
from ..database import get_db, SessionLocal
from ..models_db import BatchJob, Prediction
from ..inference_client import run_prediction



router = APIRouter()


# -----------------------------
# BACKGROUND WORKER (SAFE)
# -----------------------------
def process_batch(job_id: str, smiles_list: List[str]):
    db = SessionLocal()

    try:
        job = db.query(BatchJob).filter(BatchJob.id == job_id).first()

        if not job:
            print("BATCH ERROR: Job not found")
            return

        job.status = "running"
        db.commit()

        results = []

        for i, smiles in enumerate(smiles_list):
            try:
                result = run_prediction(smiles, "auto")

                if result is None:
                    continue

                result_id = str(uuid4())

                result["id"] = result_id
                result["cached"] = False

                # store prediction
                db_record = Prediction(
                    id=result_id,
                    smiles=smiles,
                    health_score=result["health_score"],
                    full_response=result,
                    model_used=result["model_used"],
                    fallback_reason=result.get("fallback_reason"),
                    inference_ms=result["inference_ms"],
                )

                db.add(db_record)
                db.commit()

                results.append(result)

                # update progress
                job.completed = i + 1
                db.commit()

            except Exception as e:
                print("ERROR processing SMILES:", smiles)
                print("DETAIL:", str(e))
                continue

        # final update
        job.status = "complete"
        job.results = results
        db.commit()

    except Exception as e:
        print("BATCH FATAL ERROR:", str(e))

        job = db.query(BatchJob).filter(BatchJob.id == job_id).first()
        if job:
            job.status = "failed"
            db.commit()

    finally:
        db.close()


# -----------------------------
# CREATE BATCH JOB
# -----------------------------
@router.post("/batch", response_model=BatchResponse, status_code=202)
def create_batch(
    request: BatchRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    smiles_list = request.smiles_list

    if not smiles_list:
        raise HTTPException(status_code=400, detail="Empty batch")

    if len(smiles_list) > 100:
        raise HTTPException(status_code=400, detail="Max 100 SMILES allowed")

    job_id = str(uuid4())

    job = BatchJob(
        id=job_id,
        status="queued",
        total=len(smiles_list),
        completed=0,
        results=[]
    )

    db.add(job)
    db.commit()
    db.refresh(job)   # 🔥 IMPORTANT

    # start background task
    background_tasks.add_task(process_batch, job_id, smiles_list)

    return {
        "job_id": job_id,
        "status": "queued",
        "total": len(smiles_list)
    }


# -----------------------------
# GET STATUS
# -----------------------------
@router.get("/batch/{job_id}/status", response_model=BatchStatusResponse)
def get_batch_status(job_id: str, db: Session = Depends(get_db)):
    job = db.query(BatchJob).filter(BatchJob.id == job_id).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return {
        "job_id": job.id,
        "status": job.status,
        "total": job.total,
        "completed": job.completed,
        "results": job.results if job.status == "complete" else None
    }

# -----------------------------
# CSV UPLOAD ENDPOINT
# -----------------------------
@router.post("/batch/upload", response_model=BatchResponse, status_code=202)
def upload_batch_csv(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db)
):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files allowed")

    try:
        contents = file.file.read().decode("utf-8")
        csv_reader = csv.DictReader(io.StringIO(contents))

        if "smiles" not in csv_reader.fieldnames:
            raise HTTPException(status_code=400, detail="CSV must contain 'smiles' column")

        smiles_list = []

        for row in csv_reader:
            smiles = row.get("smiles", "").strip()
            if smiles:
                smiles_list.append(smiles)

        if not smiles_list:
            raise HTTPException(status_code=400, detail="No valid SMILES found")

        if len(smiles_list) > 100:
            raise HTTPException(status_code=400, detail="Max 100 SMILES allowed")

        # create batch job (reuse same logic)
        job_id = str(uuid4())

        job = BatchJob(
            id=job_id,
            status="queued",
            total=len(smiles_list),
            completed=0,
            results=[]
        )

        db.add(job)
        db.commit()
        db.refresh(job)

        background_tasks.add_task(process_batch, job_id, smiles_list)

        return {
            "job_id": job_id,
            "status": "queued",
            "total": len(smiles_list)
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"CSV parsing error: {str(e)}")