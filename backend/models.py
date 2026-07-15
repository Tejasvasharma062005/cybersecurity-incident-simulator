from sqlalchemy import Column, Integer, String, Text, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class User(Base):
    __tablename__ = "users"

    id            = Column(Integer, primary_key=True, index=True)
    first_name    = Column(String(100), nullable=False)
    last_name     = Column(String(100), nullable=False)
    gender        = Column(String(20), nullable=False)
    email         = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    age           = Column(Integer, nullable=False)
    created_at    = Column(DateTime, server_default=func.now())

    sessions = relationship("SimulationSession", back_populates="user", cascade="all, delete-orphan")


class SimulationSession(Base):
    __tablename__ = "simulation_sessions"

    id                = Column(Integer, primary_key=True, index=True)
    user_id           = Column(Integer, ForeignKey("users.id"), nullable=True)
    scenario_id       = Column(String(100), nullable=False)   # ID from scenarios.py
    scenario_type     = Column(String(255), nullable=False)    # human-readable title
    current_step      = Column(Integer, default=0)
    total_steps       = Column(Integer, default=0)
    score             = Column(Integer, default=0)
    is_completed      = Column(Boolean, default=False)
    is_game_over      = Column(Boolean, default=False)
    game_over_reason  = Column(String(255), nullable=True)
    created_at        = Column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="sessions")
    step_results = relationship("StepResult", back_populates="session", cascade="all, delete-orphan")


class StepResult(Base):
    __tablename__ = "step_results"

    id             = Column(Integer, primary_key=True, index=True)
    session_id     = Column(Integer, ForeignKey("simulation_sessions.id"), nullable=False)
    step_index     = Column(Integer, nullable=False)
    step_title     = Column(String(255), nullable=False)
    step_type      = Column(String(50), nullable=False)
    user_answer    = Column(Text, nullable=True)
    is_correct     = Column(Boolean, default=False)
    points_earned  = Column(Integer, default=0)
    created_at     = Column(DateTime, server_default=func.now())

    session = relationship("SimulationSession", back_populates="step_results")