from __future__ import annotations

import json
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.db.repository import get_run, list_runs
from app.schemas.runs import RunDetailResponse, RunsListResponse, RunSummary

router = APIRouter()


@router.get("", response_model=RunsListResponse)
def api_list_runs(
    limit: int = 20,
    offset: int = 0,
    run_type: str | None = None,
    db: Session = Depends(get_db),
) -> RunsListResponse:
    limit = max(1, min(limit, 200))
    offset = max(0, offset)

    rows = list_runs(db, limit=limit, offset=offset, run_type=run_type)

    items: list[RunSummary] = []
    for r in rows:
        items.append(
            RunSummary(
                run_id=r.run_id,
                run_type=r.run_type,
                created_at=r.created_at,
                has_result_csv=r.result_csv is not None,
            )
        )

    return RunsListResponse(items=items, limit=limit, offset=offset, run_type=run_type)


@router.get("/{run_id}", response_model=RunDetailResponse)
def api_get_run(run_id: str, db: Session = Depends(get_db)) -> RunDetailResponse:
    rec = get_run(db, run_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Run not found")

    return RunDetailResponse(
        run_id=rec.run_id,
        run_type=rec.run_type,
        created_at=rec.created_at,
        input=json.loads(rec.input_json),
        output=json.loads(rec.output_json),
        has_result_csv=rec.result_csv is not None,
    )


@router.get("/{run_id}/result.csv")
def api_get_run_csv(run_id: str, db: Session = Depends(get_db)) -> Response:
    rec = get_run(db, run_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Run not found")
    if rec.result_csv is None:
        raise HTTPException(status_code=404, detail="No CSV is available for this run")

    return Response(
        content=rec.result_csv,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="run_{run_id}.csv"'},
    )
