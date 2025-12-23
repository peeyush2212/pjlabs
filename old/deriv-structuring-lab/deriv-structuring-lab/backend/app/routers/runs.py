from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db import get_db
from app.models import Run
from app.schemas import RunRecord

router = APIRouter(prefix="/runs", tags=["runs"])


def _to_record(model: Run) -> RunRecord:
    return RunRecord(
        id=model.id,
        created_at=model.created_at,
        kind=model.kind,
        input_payload=model.input_payload,
        output_payload=model.output_payload,
    )


@router.get("", response_model=list[RunRecord])
def list_runs(
    kind: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    limit = min(limit, settings.RUNS_MAX_RETURN)

    stmt = select(Run).order_by(desc(Run.created_at)).limit(limit)
    if kind:
        stmt = stmt.where(Run.kind == kind)

    rows = db.execute(stmt).scalars().all()
    return [_to_record(r) for r in rows]


@router.get("/{run_id}", response_model=RunRecord)
def get_run(run_id: str, db: Session = Depends(get_db)):
    r = db.get(Run, run_id)
    if not r:
        raise HTTPException(status_code=404, detail="Run not found")
    return _to_record(r)
