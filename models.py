from sqlalchemy import String, Integer, Float, Boolean, DateTime, ForeignKey, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from .database import Base

class User(Base):
    __tablename__="users"
    id: Mapped[int]=mapped_column(primary_key=True)
    email: Mapped[str]=mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str]=mapped_column(String(255))
    role: Mapped[str]=mapped_column(String(20), default="subscriber")
    is_active: Mapped[bool]=mapped_column(Boolean, default=True)
    created_at= mapped_column(DateTime(timezone=True), server_default=func.now())

class Circle(Base):
    __tablename__="circles"
    id: Mapped[int]=mapped_column(primary_key=True)
    name: Mapped[str]=mapped_column(String(100), unique=True)
    code: Mapped[str]=mapped_column(String(20), unique=True)
    state: Mapped[str]=mapped_column(String(100), default="Gujarat")

class Subscriber(Base):
    __tablename__="subscribers"
    id: Mapped[int]=mapped_column(primary_key=True)
    user_id: Mapped[int|None]=mapped_column(ForeignKey("users.id"), unique=True, nullable=True)
    mobile: Mapped[str]=mapped_column(String(15), unique=True, index=True)
    full_name: Mapped[str]=mapped_column(String(120))
    circle_id: Mapped[int|None]=mapped_column(ForeignKey("circles.id"))
    status: Mapped[str]=mapped_column(String(20), default="active")
    ported_out: Mapped[bool]=mapped_column(Boolean, default=False)
    created_at=mapped_column(DateTime(timezone=True), server_default=func.now())

class Plan(Base):
    __tablename__="plans"
    id: Mapped[int]=mapped_column(primary_key=True)
    name: Mapped[str]=mapped_column(String(120), index=True)
    price: Mapped[float]=mapped_column(Float)
    validity_days: Mapped[int]=mapped_column(Integer)
    data_gb: Mapped[float]=mapped_column(Float)
    voice_minutes: Mapped[int]=mapped_column(Integer, default=0)
    sms_count: Mapped[int]=mapped_column(Integer, default=0)
    circle_id: Mapped[int|None]=mapped_column(ForeignKey("circles.id"))
    is_active: Mapped[bool]=mapped_column(Boolean, default=True)

class Subscription(Base):
    __tablename__="subscriptions"
    id: Mapped[int]=mapped_column(primary_key=True)
    subscriber_id: Mapped[int]=mapped_column(ForeignKey("subscribers.id"), index=True)
    plan_id: Mapped[int]=mapped_column(ForeignKey("plans.id"))
    start_date: Mapped[str]=mapped_column(String(30))
    end_date: Mapped[str]=mapped_column(String(30))
    status: Mapped[str]=mapped_column(String(20), default="active")

class Recharge(Base):
    __tablename__="recharges"
    id: Mapped[int]=mapped_column(primary_key=True)
    subscriber_id: Mapped[int]=mapped_column(ForeignKey("subscribers.id"), index=True)
    plan_id: Mapped[int]=mapped_column(ForeignKey("plans.id"))
    amount: Mapped[float]=mapped_column(Float)
    transaction_ref: Mapped[str]=mapped_column(String(80), unique=True)
    status: Mapped[str]=mapped_column(String(20), default="successful")
    created_at=mapped_column(DateTime(timezone=True), server_default=func.now())

class Usage(Base):
    __tablename__="usage_records"
    id: Mapped[int]=mapped_column(primary_key=True)
    subscriber_id: Mapped[int]=mapped_column(ForeignKey("subscribers.id"), index=True)
    amount_mb: Mapped[float]=mapped_column(Float)
    source_unit: Mapped[str]=mapped_column(String(5), default="MB")
    recorded_at: Mapped[str]=mapped_column(String(40))

class Complaint(Base):
    __tablename__="complaints"
    id: Mapped[int]=mapped_column(primary_key=True)
    subscriber_id: Mapped[int]=mapped_column(ForeignKey("subscribers.id"), index=True)
    description: Mapped[str]=mapped_column(Text)
    channel: Mapped[str]=mapped_column(String(30), default="app")
    dedupe_key: Mapped[str|None]=mapped_column(String(64), index=True)
    status: Mapped[str]=mapped_column(String(20), default="open")
    created_at=mapped_column(DateTime(timezone=True), server_default=func.now())

class PlanChange(Base):
    __tablename__="plan_changes"
    id: Mapped[int]=mapped_column(primary_key=True)
    subscriber_id: Mapped[int]=mapped_column(ForeignKey("subscribers.id"), index=True)
    old_plan_id: Mapped[int|None]=mapped_column(ForeignKey("plans.id"))
    new_plan_id: Mapped[int]=mapped_column(ForeignKey("plans.id"))
    reason: Mapped[str]=mapped_column(String(255), default="customer request")
    changed_at=mapped_column(DateTime(timezone=True), server_default=func.now())
