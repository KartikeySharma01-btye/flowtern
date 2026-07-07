from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.agent_run import AgentRun, AgentRunStatus
from app.models.user import User

router = APIRouter(prefix="/monitoring", tags=["monitoring"])


@router.get("/runs")
def get_agent_runs(limit: int = 50, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    runs = db.query(AgentRun).order_by(AgentRun.started_at.desc()).limit(limit).all()
    return [{"id": str(r.id), "agent_name": r.agent_name, "status": r.status,
             "input_summary": r.input_summary, "output_summary": r.output_summary,
             "error_message": r.error_message, "duration_ms": r.duration_ms,
             "tokens_used": r.tokens_used, "cost_usd": r.cost_usd,
             "started_at": r.started_at, "finished_at": r.finished_at} for r in runs]


@router.get("/stats")
def get_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    total = db.query(AgentRun).count()
    success = db.query(AgentRun).filter(AgentRun.status == AgentRunStatus.SUCCESS).count()
    failed = db.query(AgentRun).filter(AgentRun.status == AgentRunStatus.FAILED).count()
    total_cost = db.query(AgentRun).with_entities(AgentRun.cost_usd).all()
    cost_sum = sum(r.cost_usd for r in total_cost if r.cost_usd)
    return {"total_runs": total, "successful": success, "failed": failed, "total_cost_usd": round(cost_sum, 4)}
