import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, BackgroundTasks, HTTPException, status
from pydantic import BaseModel, Field

router = APIRouter()

# In-memory storage
reports_store: Dict[str, Dict[str, Any]] = {}
notification_log: List[Dict[str, Any]] = []


# --- Pydantic Schemas ---
class ReportRequest(BaseModel):
    report_type: str = Field(..., examples=["student_grades"])
    rows: int = Field(default=100, ge=1, examples=[250])


class NotificationRequest(BaseModel):
    recipient: str = Field(..., examples=["admin@university.edu"])
    message: str = Field(..., examples=["Your semester report is ready."])


# --- Background Task Functions ---
def generate_report(report_id: str, report_type: str, rows: int) -> None:
    """Simulate long-running report generation through pending -> processing -> complete."""
    if report_id not in reports_store:
        return

    # Brief pause so an immediate GET /reports/{report_id} can observe "pending"
    time.sleep(0.5)
    reports_store[report_id]["status"] = "processing"

    # Simulate heavy report computation (e.g., 2 seconds)
    time.sleep(2.0)

    reports_store[report_id]["status"] = "complete"
    reports_store[report_id]["result"] = {
        "report_type": report_type,
        "rows_processed": rows,
        "summary": f"Generated {report_type} report with {rows} rows.",
        "completed_at": datetime.now(timezone.utc).isoformat(),
    }


def send_notification(recipient: str, message: str) -> None:
    """Simulate sending an email/notification, then record it in the in-memory log."""
    time.sleep(1.5)
    notification_log.append(
        {
            "recipient": recipient,
            "message": message,
            "status": "delivered",
            "sent_at": datetime.now(timezone.utc).isoformat(),
        }
    )


# --- Endpoints ---

# 1. Schedule Report Generation — POST /reports
@router.post("", status_code=status.HTTP_202_ACCEPTED)
def create_report(payload: ReportRequest, background_tasks: BackgroundTasks):
    report_id = str(uuid.uuid4())

    reports_store[report_id] = {
        "report_id": report_id,
        "report_type": payload.report_type,
        "rows": payload.rows,
        "status": "pending",
        "result": None,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    background_tasks.add_task(
        generate_report,
        report_id=report_id,
        report_type=payload.report_type,
        rows=payload.rows,
    )

    return {
        "report_id": report_id,
        "status": "pending",
        "message": "Report generation scheduled.",
    }


# 2. Schedule Notification — POST /reports/notifications
@router.post("/notifications", status_code=status.HTTP_202_ACCEPTED)
def queue_notification(payload: NotificationRequest, background_tasks: BackgroundTasks):
    background_tasks.add_task(
        send_notification,
        recipient=payload.recipient,
        message=payload.message,
    )

    return {
        "status": "queued",
        "recipient": payload.recipient,
        "message": "Notification queued for background delivery.",
    }


# 3. View Notification Log — GET /reports/notifications/log
# (Placed BEFORE /{report_id} so "notifications" is not captured as a report_id)
@router.get("/notifications/log")
def get_notification_log():
    return {
        "total_sent": len(notification_log),
        "notifications": notification_log,
    }


# 4. Check Report Status — GET /reports/{report_id}
@router.get("/{report_id}")
def get_report_status(report_id: str):
    report = reports_store.get(report_id)
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Report '{report_id}' not found.",
        )
    return report