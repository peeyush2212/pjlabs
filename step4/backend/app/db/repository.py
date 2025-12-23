from __future__ import annotations

import json
import uuid
from typing import Any

from sqlalchemy.orm import Session

from app.db.models import RunRecord


def _dumps(payload: Any) -> str:
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def create_run(
    db: Session,
    *,
    run_type: str,
    input_payload: dict[str, Any],
    output_payload: dict[str, Any],
    result_csv: str | None = None,
    run_id: str | None = None,
) -> str:
    rid = run_id or str(uuid.uuid4())
    rec = RunRecord(
        run_id=rid,
        run_type=run_type,
        input_json=_dumps(input_payload),
        output_json=_dumps(output_payload),
        result_csv=result_csv,
    )
    db.add(rec)
    db.commit()
    return rid


def list_runs(
    db: Session,
    *,
    limit: int = 20,
    offset: int = 0,
    run_type: str | None = None,
) -> list[RunRecord]:
    q = db.query(RunRecord)
    if run_type:
        q = q.filter(RunRecord.run_type == run_type)
    q = q.order_by(RunRecord.created_at.desc(), RunRecord.id.desc())
    return q.offset(offset).limit(limit).all()


def get_run(db: Session, run_id: str) -> RunRecord | None:
    return db.query(RunRecord).filter(RunRecord.run_id == run_id).first()
