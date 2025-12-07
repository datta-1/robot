from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime

from app import models, schemas
from app.auth import get_password_hash, verify_password


def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()


def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = models.User(
        username=user.username,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, username: str, password: str):
    user = get_user_by_username(db, username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user


def get_robot_by_id(db: Session, robot_id: str):
    return db.query(models.Robot).filter(models.Robot.robot_id == robot_id).first()


def get_robots(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Robot).offset(skip).limit(limit).all()


def create_robot(db: Session, robot: schemas.RobotCreate):
    db_robot = models.Robot(
        robot_id=robot.robot_id,
        name=robot.name,
        type=robot.type,
        status=robot.status
    )
    db.add(db_robot)
    db.commit()
    db.refresh(db_robot)
    return db_robot


def update_robot_status(db: Session, robot_id: str, status_update: schemas.RobotStatusUpdate):
    db_robot = get_robot_by_id(db, robot_id)
    
    if status_update.battery_percent is not None:
        db_robot.battery_percent = status_update.battery_percent
    if status_update.location is not None:
        db_robot.location = status_update.location
    if status_update.mode is not None:
        db_robot.mode = status_update.mode
    if status_update.error_state is not None:
        db_robot.error_state = status_update.error_state
    if status_update.status is not None:
        db_robot.status = status_update.status
    
    db_robot.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(db_robot)
    return db_robot


def delete_robot(db: Session, robot_id: str):
    db_robot = get_robot_by_id(db, robot_id)
    db.delete(db_robot)
    db.commit()
    return True


def create_log(db: Session, log: schemas.LogCreate):
    db_log = models.Log(
        robot_id=log.robot_id,
        log_type=log.log_type,
        message=log.message
    )
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log


def get_logs_by_robot(db: Session, robot_id: str, skip: int = 0, limit: int = 100, log_type: str = None):
    query = db.query(models.Log).filter(models.Log.robot_id == robot_id)
    
    if log_type:
        query = query.filter(models.Log.log_type == log_type)
    
    return query.order_by(models.Log.timestamp.desc()).offset(skip).limit(limit).all()


def get_all_logs(db: Session, skip: int = 0, limit: int = 100, log_type: str = None):
    query = db.query(models.Log)
    
    if log_type:
        query = query.filter(models.Log.log_type == log_type)
    
    return query.order_by(models.Log.timestamp.desc()).offset(skip).limit(limit).all()
