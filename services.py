from sqlalchemy.orm import Session
from sqlalchemy import select, func
from fastapi import HTTPException
from .models import Subscriber, Complaint, Usage, Plan
from .repositories import Repository
class TelecomService:
    def __init__(self,db:Session): self.db=db; self.repo=Repository(db)
    def create_subscriber(self,data):
        if data.ported_out and data.status=="active": data.status="inactive"
        return self.repo.save(Subscriber(**data.model_dump()))
    def create_usage(self,data):
        unit=data.unit.upper()
        if unit not in ("MB","GB"): raise HTTPException(422,"unit must be MB or GB")
        mb=data.amount*1024 if unit=="GB" else data.amount
        return self.repo.save(Usage(subscriber_id=data.subscriber_id,amount_mb=mb,source_unit=unit,recorded_at=data.recorded_at))
    def create_complaint(self,data):
        if data.dedupe_key:
            old=self.db.scalar(select(Complaint).where(Complaint.subscriber_id==data.subscriber_id,Complaint.dedupe_key==data.dedupe_key))
            if old: return old
        return self.repo.save(Complaint(**data.model_dump()))
    def plan_search(self,q=None,min_price=None,max_price=None,min_validity=None,offset=0,limit=20):
        stmt=select(Plan).where(Plan.is_active==True)
        if q: stmt=stmt.where(Plan.name.ilike(f"%{q}%"))
        if min_price is not None: stmt=stmt.where(Plan.price>=min_price)
        if max_price is not None: stmt=stmt.where(Plan.price<=max_price)
        if min_validity is not None: stmt=stmt.where(Plan.validity_days>=min_validity)
        return self.db.scalars(stmt.order_by(Plan.price).offset(offset).limit(min(limit,100))).all()
