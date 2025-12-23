from __future__ import annotations

import json
import uuid
from typing import Any

from sqlalchemy.orm import Session

from app.db.models import PortfolioRecord, RunRecord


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


# -----------------
# Portfolio storage
# -----------------


def create_portfolio(
    db: Session,
    *,
    name: str,
    definition: dict[str, Any],
    portfolio_id: str | None = None,
) -> str:
    pid = portfolio_id or str(uuid.uuid4())
    rec = PortfolioRecord(portfolio_id=pid, name=name, definition_json=_dumps(definition))
    db.add(rec)
    db.commit()
    return pid


def list_portfolios(db: Session, *, limit: int = 100, offset: int = 0) -> list[PortfolioRecord]:
    q = db.query(PortfolioRecord).order_by(PortfolioRecord.updated_at.desc(), PortfolioRecord.id.desc())
    return q.offset(offset).limit(limit).all()


def get_portfolio(db: Session, portfolio_id: str) -> PortfolioRecord | None:
    return db.query(PortfolioRecord).filter(PortfolioRecord.portfolio_id == portfolio_id).first()


def update_portfolio(db: Session, *, portfolio_id: str, name: str, definition: dict[str, Any]) -> bool:
    rec = get_portfolio(db, portfolio_id)
    if not rec:
        return False
    rec.name = name
    rec.definition_json = _dumps(definition)
    db.add(rec)
    db.commit()
    return True


def delete_portfolio(db: Session, *, portfolio_id: str) -> bool:
    rec = get_portfolio(db, portfolio_id)
    if not rec:
        return False
    db.delete(rec)
    db.commit()
    return True
