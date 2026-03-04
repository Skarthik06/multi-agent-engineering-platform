import os
import sys
from datetime import datetime, timedelta

# Add backend directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.base import SessionLocal
from app.db.models import JiraSprint

def seed_sprints():
    db = SessionLocal()
    
    # Check if sprints exist
    existing = db.query(JiraSprint).count()
    if existing > 0:
        print(f"Found {existing} Jira sprints. No need to seed.")
        db.close()
        return

    now = datetime.utcnow()
    
    mock_sprints = [
        JiraSprint(
            jira_id="SPRINT-101",
            name="Platform MVP Sprint",
            velocity=35,
            completed_points=35,
            committed_points=35,
            start_date=now - timedelta(days=28),
            end_date=now - timedelta(days=14)
        ),
        JiraSprint(
            jira_id="SPRINT-102",
            name="Auth & Security Hardening",
            velocity=40,
            completed_points=38,
            committed_points=45,
            start_date=now - timedelta(days=14),
            end_date=now - timedelta(days=0)
        ),
        JiraSprint(
            jira_id="SPRINT-103",
            name="Agent Orchestration AI",
            velocity=0,
            completed_points=0,
            committed_points=50,
            start_date=now,
            end_date=now + timedelta(days=14)
        )
    ]
    
    db.add_all(mock_sprints)
    db.commit()
    print("Seeded 3 mock Jira Sprints successfully.")
    db.close()

if __name__ == "__main__":
    seed_sprints()
