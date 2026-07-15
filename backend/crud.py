import re
from sqlalchemy.orm import Session
import bcrypt
from typing import List, Dict, Any, Optional
import models

# ─── Password Hashing ────────────────────────────────────────────────────────

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    except Exception:
        return False


# ─── User CRUD ───────────────────────────────────────────────────────────────

def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    """Look up a user by email address."""
    return db.query(models.User).filter(models.User.email == email).first()


def create_user(
    db: Session,
    first_name: str,
    last_name: str,
    gender: str,
    email: str,
    password: str,
    age: int,
) -> models.User:
    """Register a new user. Raises ValueError if email already exists."""
    existing = get_user_by_email(db, email)
    if existing:
        raise ValueError("An account with this email already exists.")

    hashed = hash_password(password)
    user = models.User(
        first_name=first_name.strip(),
        last_name=last_name.strip(),
        gender=gender.strip(),
        email=email.strip().lower(),
        password_hash=hashed,
        age=age,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user_password(db: Session, email: str, new_password: str) -> models.User:
    """Update password for a user lookup by email."""
    user = get_user_by_email(db, email.strip().lower())
    if not user:
        raise ValueError("User not found")
    user.password_hash = hash_password(new_password)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> Optional[models.User]:
    """Verify email+password. Returns User on success, None on failure."""
    user = get_user_by_email(db, email.strip().lower())
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


# ─── Simulation Session CRUD ─────────────────────────────────────────────────

def create_simulation_session(
    db: Session,
    user_id: int,
    scenario_id: str,
    scenario_title: str,
    total_steps: int,
) -> models.SimulationSession:
    """Create a new simulation session for a user."""
    session = models.SimulationSession(
        user_id=user_id,
        scenario_id=scenario_id,
        scenario_type=scenario_title,
        current_step=0,
        total_steps=total_steps,
        score=0,
        is_completed=False,
        is_game_over=False,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def record_step_result(
    db: Session,
    session_id: int,
    step_index: int,
    step_title: str,
    step_type: str,
    user_answer: str,
    is_correct: bool,
    points: int,
) -> models.StepResult:
    """Record the result of a single simulation step."""
    result = models.StepResult(
        session_id=session_id,
        step_index=step_index,
        step_title=step_title,
        step_type=step_type,
        user_answer=user_answer,
        is_correct=is_correct,
        points_earned=points,
    )
    db.add(result)

    # Update session progress
    session = db.query(models.SimulationSession).filter(
        models.SimulationSession.id == session_id
    ).first()
    if session:
        session.current_step = step_index + 1
        session.score += points
        if session.current_step >= session.total_steps:
            session.is_completed = True

    db.commit()
    db.refresh(result)
    return result


def get_session(db: Session, session_id: int) -> Optional[models.SimulationSession]:
    """Get a simulation session by ID."""
    return db.query(models.SimulationSession).filter(
        models.SimulationSession.id == session_id
    ).first()


def get_user_sessions(db: Session, user_id: int) -> List[models.SimulationSession]:
    """Get all sessions for a user, most recent first."""
    return (
        db.query(models.SimulationSession)
        .filter(models.SimulationSession.user_id == user_id)
        .order_by(models.SimulationSession.id.desc())
        .all()
    )


def get_session_results(db: Session, session_id: int) -> List[models.StepResult]:
    """Get all step results for a session, in order."""
    return (
        db.query(models.StepResult)
        .filter(models.StepResult.session_id == session_id)
        .order_by(models.StepResult.step_index)
        .all()
    )


def delete_simulation_session(db: Session, session_id: int) -> bool:
    """Delete a simulation session and its step results."""
    session = get_session(db, session_id)
    if not session:
        return False
    db.delete(session)
    db.commit()
    return True


def get_user_stats(db: Session, user_id: int) -> Dict[str, Any]:
    """Get aggregate stats for a user's dashboard."""
    sessions = get_user_sessions(db, user_id)
    completed = [s for s in sessions if s.is_completed]
    total_score = sum(s.score for s in sessions)
    return {
        "total_simulations": len(sessions),
        "completed": len(completed),
        "total_score": total_score,
        "categories_tried": len(set(s.scenario_id.split("_")[0] for s in sessions)) if sessions else 0,
    }


# ─── Password Strength Checker ───────────────────────────────────────────────

def check_password_strength(password: str) -> Dict[str, Any]:
    """Check if a password meets the required strength criteria."""
    checks = {
        "min_length": len(password) >= 12,
        "has_upper": bool(re.search(r"[A-Z]", password)),
        "has_lower": bool(re.search(r"[a-z]", password)),
        "has_digit": bool(re.search(r"\d", password)),
        "has_symbol": bool(re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>/?]", password)),
        "no_common": not any(w in password.lower() for w in ["admin", "password", "123", "qwerty"]),
    }
    return {
        "is_strong": all(checks.values()),
        "checks": checks,
    }
