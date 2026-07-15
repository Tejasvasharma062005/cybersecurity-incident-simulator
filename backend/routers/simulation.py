from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import crud, models, schemas
from database import get_db
from typing import List

router = APIRouter(
    prefix="/api",
    tags=["Simulation"]
)


@router.post("/register")
def register_user(request: schemas.UserCreate, db: Session = Depends(get_db)):
    try:
        user = crud.create_user(
            db,
            first_name=request.first_name,
            last_name=request.last_name,
            gender=request.gender,
            email=request.email,
            password=request.password,
            age=request.age
        )
        return {"status": "success", "user_id": user.id, "email": user.email}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/login")
def login_user(request: schemas.UserLogin, db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, request.email, request.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return {"status": "success", "user_id": user.id, "first_name": user.first_name}


@router.post("/session")
def start_session(user_id: int, scenario_id: str, scenario_title: str, total_steps: int, db: Session = Depends(get_db)):
    try:
        session = crud.create_simulation_session(db, user_id, scenario_id, scenario_title, total_steps)
        return {"status": "success", "session_id": session.id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/session/{session_id}")
def get_session(session_id: int, db: Session = Depends(get_db)):
    session = crud.get_session(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    results = crud.get_session_results(db, session_id)
    return {
        "session_id": session.id,
        "scenario_id": session.scenario_id,
        "scenario_title": session.scenario_type,
        "current_step": session.current_step,
        "total_steps": session.total_steps,
        "score": session.score,
        "is_completed": session.is_completed,
        "results": [
            {
                "step_index": r.step_index,
                "step_title": r.step_title,
                "is_correct": r.is_correct,
                "points": r.points_earned
            } for r in results
        ]
    }


@router.delete("/session/{session_id}")
def delete_session(session_id: int, db: Session = Depends(get_db)):
    success = crud.delete_simulation_session(db, session_id)
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"status": "deleted", "session_id": session_id}