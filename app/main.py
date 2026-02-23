from fastapi import FastAPI, status, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

app = FastAPI(title="Workout Tracker API", version="1.0")


def time_now():
    return datetime.utcnow().isoformat() + "Z"

class WorkOutCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: Optional[str] = Field(default=None, max_length=500)

class WorkOut(BaseModel):
    id: int 
    name: str
    description: Optional[str] = None
    completed: bool = False
    completed_at: str
    updated_at: str

class ExerciseEntryCreate(BaseModel):
    name: str = Field(min_length=0, max_length=120)
    number_of_sets: int = Field(gt=0)
    number_of_reps: int = Field(gt=0)
    description: Optional[str] = Field(default=None, max_length=500)
    
class ExerciseEntry(BaseModel):
    id: int
    workout_id: int
    name: str
    number_of_reps: int
    number_of_sets: int
    description: Optional[str] = None
    completed_at: str
    updated_at: str
        

workouts: dict[int, WorkOut] = {}
exercise_entries: dict[int, ExerciseEntry] = {}

next_workout_id: int = 1
next_exercise_id: int = 1

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/workouts", response_model=WorkOut, status_code=status.HTTP_201_CREATED)
def create_workout(payload: WorkOutCreate):
    global next_workout_id
    ts = time_now()
    w = WorkOut(
        id = next_workout_id,
        name = payload.name,
        description=payload.description,
        completed=False,
        completed_at=ts,
        updated_at=ts
    )
    workouts[next_workout_id] = w
    next_workout_id += 1
    return w


@app.get("/workouts", response_model=List[WorkOut])
def list_workouts():
    return list(workouts.values())

@app.get("/workouts/{workout_id}", response_model=WorkOut)
def get_workout(workout_id: int):
    workout = workouts.get(workout_id)
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")
    return workout

@app.post("/workouts/{workout_id}/exercises", response_model=ExerciseEntry, status_code=status.HTTP_201_CREATED)
def add_exercise_to_workout(workout_id: int, payload: ExerciseEntryCreate):
    global next_exercise_id
    if workout_id not in workouts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workout not found")
    ts = time_now()
    ex = ExerciseEntry(
        id=next_exercise_id,
        workout_id=workout_id,
        name=payload.name,
        number_of_sets=payload.number_of_sets,
        number_of_reps=payload.number_of_reps,
        description=payload.description,
        completed_at=ts,
        updated_at=ts
    )
    exercise_entries[next_exercise_id] = ex
    next_exercise_id += 1
    
    w = workouts[workout_id]
    workouts[workout_id] = WorkOut(**{**w.model_dump(), "updated_at": ts})
    return ex
    


