from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List
import uvicorn

from app.database import engine, get_db, Base
from app import models, schemas, crud, auth

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Robot Management API",
    description="REST API for managing robots, their status, and activity logs",
    version="1.0.0"
)

security = HTTPBearer()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    payload = auth.verify_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload


@app.get("/")
def read_root():
    return {
        "message": "Robot Management API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.post("/auth/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_username(db, username=user.username)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    return crud.create_user(db=db, user=user)


@app.post("/auth/login", response_model=schemas.Token)
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):
    db_user = crud.authenticate_user(db, user.username, user.password)
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = auth.create_access_token(data={"sub": db_user.username})
    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/robots", response_model=schemas.RobotResponse, status_code=status.HTTP_201_CREATED)
def create_robot(
    robot: schemas.RobotCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    db_robot = crud.get_robot_by_id(db, robot_id=robot.robot_id)
    if db_robot:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Robot with ID '{robot.robot_id}' already exists"
        )
    return crud.create_robot(db=db, robot=robot)


@app.get("/robots", response_model=List[schemas.RobotResponse])
def get_all_robots(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    robots = crud.get_robots(db, skip=skip, limit=limit)
    return robots


@app.get("/robots/{robot_id}", response_model=schemas.RobotResponse)
def get_robot(
    robot_id: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    db_robot = crud.get_robot_by_id(db, robot_id=robot_id)
    if db_robot is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Robot with ID '{robot_id}' not found"
        )
    return db_robot


@app.put("/robots/{robot_id}/status", response_model=schemas.RobotResponse)
def update_robot_status(
    robot_id: str,
    status_update: schemas.RobotStatusUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    db_robot = crud.get_robot_by_id(db, robot_id=robot_id)
    if db_robot is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Robot with ID '{robot_id}' not found"
        )
    
    updated_robot = crud.update_robot_status(db=db, robot_id=robot_id, status_update=status_update)
    
    log_message = f"Status updated - Battery: {status_update.battery_percent}%, Mode: {status_update.mode}"
    if status_update.error_state:
        log_message += f", Error: {status_update.error_state}"
    
    log = schemas.LogCreate(
        robot_id=robot_id,
        log_type="status_update",
        message=log_message
    )
    crud.create_log(db=db, log=log)
    
    return updated_robot


@app.delete("/robots/{robot_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_robot(
    robot_id: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    db_robot = crud.get_robot_by_id(db, robot_id=robot_id)
    if db_robot is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Robot with ID '{robot_id}' not found"
        )
    crud.delete_robot(db=db, robot_id=robot_id)
    return None


@app.post("/robots/{robot_id}/logs", response_model=schemas.LogResponse, status_code=status.HTTP_201_CREATED)
def create_robot_log(
    robot_id: str,
    log: schemas.LogCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    db_robot = crud.get_robot_by_id(db, robot_id=robot_id)
    if db_robot is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Robot with ID '{robot_id}' not found"
        )
    
    log.robot_id = robot_id
    return crud.create_log(db=db, log=log)


@app.get("/robots/{robot_id}/logs", response_model=List[schemas.LogResponse])
def get_robot_logs(
    robot_id: str,
    skip: int = 0,
    limit: int = 100,
    log_type: str = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    db_robot = crud.get_robot_by_id(db, robot_id=robot_id)
    if db_robot is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Robot with ID '{robot_id}' not found"
        )
    
    logs = crud.get_logs_by_robot(db, robot_id=robot_id, skip=skip, limit=limit, log_type=log_type)
    return logs


@app.get("/logs", response_model=List[schemas.LogResponse])
def get_all_logs(
    skip: int = 0,
    limit: int = 100,
    log_type: str = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    logs = crud.get_all_logs(db, skip=skip, limit=limit, log_type=log_type)
    return logs


@app.get("/vision/results")
def get_vision_results(current_user: dict = Depends(get_current_user)):
    return {
        "message": "Vision results endpoint - to be implemented",
        "results": []
    }


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
