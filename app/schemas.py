from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, List
from enum import Enum


class RobotMode(str, Enum):
    IDLE = "idle"
    CHARGING = "charging"
    ACTIVE = "active"


class LogType(str, Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    STATUS_UPDATE = "status_update"
    ACTIVITY = "activity"


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="Username for authentication")
    password: str = Field(..., min_length=6, description="Password (minimum 6 characters)")


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class RobotCreate(BaseModel):
    robot_id: str = Field(..., min_length=1, max_length=50, description="Unique robot identifier")
    name: str = Field(..., min_length=1, max_length=100, description="Robot name")
    type: str = Field(..., min_length=1, max_length=50, description="Robot type (e.g., 'warehouse', 'delivery', 'cleaning')")
    status: str = Field(default="offline", description="Initial status")

    @validator('robot_id')
    def robot_id_alphanumeric(cls, v):
        if not v.replace('-', '').replace('_', '').isalnum():
            raise ValueError('robot_id must be alphanumeric (hyphens and underscores allowed)')
        return v


class RobotStatusUpdate(BaseModel):
    battery_percent: Optional[float] = Field(None, ge=0, le=100, description="Battery percentage (0-100)")
    location: Optional[str] = Field(None, max_length=100, description="Current location")
    mode: Optional[RobotMode] = Field(None, description="Operation mode")
    error_state: Optional[str] = Field(None, max_length=255, description="Error state description (null if no error)")
    status: Optional[str] = Field(None, max_length=50, description="General status")


class RobotResponse(BaseModel):
    id: int
    robot_id: str
    name: str
    type: str
    status: str
    battery_percent: float
    location: str
    mode: RobotMode
    error_state: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LogCreate(BaseModel):
    robot_id: str = Field(..., description="Robot ID this log belongs to")
    log_type: LogType = Field(default=LogType.INFO, description="Type of log entry")
    message: str = Field(..., min_length=1, max_length=500, description="Log message")


class LogResponse(BaseModel):
    id: int
    robot_id: str
    log_type: LogType
    message: str
    timestamp: datetime

    class Config:
        from_attributes = True
