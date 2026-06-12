from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(80), unique=True, nullable=False, index=True)
    full_name = Column(String(160), nullable=False, default="")
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="viewer")
    is_active = Column(Boolean, nullable=False, default=True)
    must_change_password = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class Person(Base):
    __tablename__ = "people"
    __table_args__ = (UniqueConstraint("name", "class_name", name="uq_people_name_class"),)

    id = Column(Integer, primary_key=True, index=True)
    stt = Column(Integer)
    name = Column(String(160), nullable=False, index=True)
    class_name = Column(String(80), nullable=False, index=True)
    tick_count = Column(Integer, nullable=False, default=0)
    status = Column(String(40), nullable=False, default="Sẵn sàng", index=True)
    note = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class Mission(Base):
    __tablename__ = "missions"

    id = Column(Integer, primary_key=True, index=True)
    mission_name = Column(String(200), nullable=False)
    mission_type = Column(String(80), nullable=False)
    tick_value = Column(Integer, nullable=False, default=1)
    created_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_by_username = Column(String(80), nullable=False, default="")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    note = Column(Text, default="")
    assignments = relationship("MissionAssignment", cascade="all, delete-orphan", back_populates="mission")


class MissionAssignment(Base):
    __tablename__ = "mission_assignments"

    id = Column(Integer, primary_key=True, index=True)
    mission_id = Column(Integer, ForeignKey("missions.id", ondelete="CASCADE"), nullable=False)
    person_id = Column(Integer, ForeignKey("people.id"), nullable=False)
    person_name = Column(String(160), nullable=False)
    class_name = Column(String(80), nullable=False, index=True)
    tick_before = Column(Integer, nullable=False)
    tick_after = Column(Integer, nullable=False)
    assigned_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    mission = relationship("Mission", back_populates="assignments")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    username = Column(String(80), nullable=False, default="")
    action = Column(String(80), nullable=False, index=True)
    target_type = Column(String(80), nullable=False, default="")
    target_id = Column(String(80), nullable=False, default="")
    detail = Column(Text, default="")
    ip_address = Column(String(80), default="")
    user_agent = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)


class Setting(Base):
    __tablename__ = "settings"

    key = Column(String(120), primary_key=True)
    value = Column(Text)
