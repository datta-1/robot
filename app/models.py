from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base


class RobotMode(str, enum.Enum):
    IDLE = "idle"
    CHARGING = "charging"
    ACTIVE = "active"


class LogType(str, enum.Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    STATUS_UPDATE = "status_update"
    ACTIVITY = "activity"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Robot(Base):
    __tablename__ = "robots"

    id = Column(Integer, primary_key=True, index=True)
    robot_id = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    type = Column(String(50), nullable=False)
    status = Column(String(50), default="offline")
    battery_percent = Column(Float, default=100.0)
    location = Column(String(100), default="unknown")
    mode = Column(Enum(RobotMode), default=RobotMode.IDLE)
    error_state = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    logs = relationship("Log", back_populates="robot", cascade="all, delete-orphan")


class Log(Base):
    __tablename__ = "logs"

    id = Column(Integer, primary_key=True, index=True)
    robot_id = Column(String(50), ForeignKey("robots.robot_id"), nullable=False)
    log_type = Column(Enum(LogType), default=LogType.INFO)
    message = Column(String(500), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

    robot = relationship("Robot", back_populates="logs")
