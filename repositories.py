from sqlalchemy.orm import Session
from sqlalchemy import select
from . import models
class Repository:
    def __init__(self, db:Session): self.db=db
    def get(self, model, item_id): return self.db.get(model,item_id)
    def list(self, model, offset=0, limit=50): return self.db.scalars(select(model).offset(offset).limit(min(limit,100))).all()
    def save(self, obj): self.db.add(obj); self.db.commit(); self.db.refresh(obj); return obj
    def delete(self,obj): self.db.delete(obj); self.db.commit()
