from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
from .db.base import SessionLocal
from .db.models import AuditLog, User
from jose import jwt
import os
import time

JWT_SECRET = os.getenv("JWT_SECRET", "supersecretkey")
JWT_ALGORITHM = "HS256"


class AuditMiddleware(BaseHTTPMiddleware):
    """
    Logs every mutating request (POST/PUT/PATCH/DELETE) to the AuditLog table.
    Extracts user from JWT token if present.
    """
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        duration_ms = round((time.time() - start_time) * 1000)

        # Log mutating actions to DB
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            db = SessionLocal()
            try:
                user_id = self._extract_user_id(request, db)
                log = AuditLog(
                    user_id=user_id,
                    action=f"{request.method} {request.url.path}",
                    details={
                        "method": request.method,
                        "path": str(request.url.path),
                        "query": str(request.url.query) if request.url.query else None,
                        "status_code": response.status_code,
                        "duration_ms": duration_ms,
                    }
                )
                db.add(log)
                db.commit()
            except Exception as e:
                print(f"AuditMiddleware: Failed to log: {e}", flush=True)
            finally:
                db.close()

        return response

    def _extract_user_id(self, request: Request, db) -> int:
        """Try to extract user_id from Bearer token."""
        try:
            auth = request.headers.get("authorization", "")
            if auth.startswith("Bearer "):
                token = auth[7:]
                payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
                username = payload.get("sub")
                if username:
                    user = db.query(User).filter(User.username == username).first()
                    if user:
                        return user.id
        except Exception:
            pass
        return None


def log_audit_event(db, user_id, action, details):
    """Helper for manual audit logging from endpoints."""
    log = AuditLog(user_id=user_id, action=action, details=details)
    db.add(log)
    db.commit()
