from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional


class UserCreate(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    gender: str = Field(..., min_length=1, max_length=20)
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=6, max_length=255)
    age: int = Field(..., ge=10, le=120)


class UserLogin(BaseModel):
    email: str
    password: str


class ChoiceBase(BaseModel):
    action_text: str
    budget_impact: int
    reputation_impact: int
    downtime_impact: int
    defense_impact: int


class ScenarioNodeBase(BaseModel):
    title: str
    description: str
    tier: int
    choices: List[ChoiceBase]


class SimulationStartRequest(BaseModel):
    theme: str


class ChoiceSubmitRequest(BaseModel):
    session_id: int
    current_node_id: int
    choice_id: int