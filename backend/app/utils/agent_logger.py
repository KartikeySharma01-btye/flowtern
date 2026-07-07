import time
from datetime import datetime
from contextlib import contextmanager
from app.core.database import SessionLocal
from app.models.agent_run import AgentRun, AgentRunStatus


@contextmanager
def log_agent_run(db, agent_name: str, campaign_id=None, input_summary: str = ""):
    # Use a SEPARATE db session for logging so it doesn't interfere with main session
    log_db = SessionLocal()
    run = AgentRun(
        agent_name=agent_name,
        campaign_id=campaign_id,
        status=AgentRunStatus.RUNNING,
        input_summary=input_summary,
        started_at=datetime.utcnow(),
    )
    log_db.add(run)
    log_db.commit()
    log_db.refresh(run)
    start = time.time()
    try:
        result = {"output": None, "tokens": None, "cost": None}
        yield result
        run.status = AgentRunStatus.SUCCESS
        run.output_summary = str(result.get("output", ""))[:500]
        run.tokens_used = result.get("tokens")
        run.cost_usd = result.get("cost")
    except Exception as e:
        run.status = AgentRunStatus.FAILED
        run.error_message = str(e)[:1000]
        print(f"[AgentLogger] Error in {agent_name}: {e}")
        raise
    finally:
        run.duration_ms = int((time.time() - start) * 1000)
        run.finished_at = datetime.utcnow()
        log_db.commit()
        log_db.close()
