import logging, uuid, os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import select
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from .database import Base, engine, get_db
from . import models, schemas
from .security import hash_password, verify_password, create_token, get_current_user, require_roles
from .repositories import Repository
from .services import TelecomService
from .cache import get_json, set_json, invalidate

logging.basicConfig(level=os.getenv("LOG_LEVEL","INFO"),format='%(asctime)s %(levelname)s %(name)s %(message)s')
log=logging.getLogger("telecom-api")
limiter=Limiter(key_func=get_remote_address, default_limits=["120/minute"])
@asynccontextmanager
async def lifespan(app:FastAPI):
    Base.metadata.create_all(bind=engine)
    yield
app=FastAPI(title="Telecom REST API",version="1.0.0",description="Prepaid plan comparison and recharge API",lifespan=lifespan)
app.state.limiter=limiter; app.add_exception_handler(RateLimitExceeded,_rate_limit_exceeded_handler)
@app.middleware("http")
async def request_log(request:Request,call_next):
    rid=str(uuid.uuid4()); response=await call_next(request); response.headers["X-Request-ID"]=rid
    log.info("request_id=%s method=%s path=%s status=%s",rid,request.method,request.url.path,response.status_code); return response
@app.exception_handler(Exception)
async def unexpected_error(request,exc):
    log.exception("Unhandled error on %s",request.url.path)
    return JSONResponse(status_code=500,content={"detail":"Internal server error","request_id":request.headers.get("x-request-id")})
def admin(): return require_roles("admin")
def staff(): return require_roles("admin","staff")
def obj_or_404(obj,label="Resource"): 
    if obj is None: raise HTTPException(404,f"{label} not found")
    return obj
@app.get("/health")
def health(): return {"status":"ok","service":"telecom-rest-api"}
@app.post("/auth/register",response_model=schemas.UserOut,status_code=201)
@limiter.limit("5/minute")
def register(request:Request,data:schemas.Register,db:Session=Depends(get_db)):
    if data.role!="subscriber": raise HTTPException(400,"Public registration only supports subscriber role")
    if db.scalar(select(models.User).where(models.User.email==data.email)): raise HTTPException(409,"Email already registered")
    return Repository(db).save(models.User(email=data.email,password_hash=hash_password(data.password),role="subscriber"))
@app.post("/auth/login")
@limiter.limit("10/minute")
def login(request:Request,data:schemas.Login,db:Session=Depends(get_db)):
    user=db.scalar(select(models.User).where(models.User.email==data.email))
    if not user or not verify_password(data.password,user.password_hash): raise HTTPException(401,"Incorrect email or password")
    return {"access_token":create_token(user),"refresh_token":create_token(user,days_minutes(7),"refresh"),"token_type":"bearer"}
def days_minutes(days): return days*24*60
@app.post("/auth/refresh")
def refresh(data:dict,db:Session=Depends(get_db)):
    from jose import jwt,JWTError
    from .security import SECRET_KEY,ALGORITHM
    try:
        p=jwt.decode(data.get("refresh_token",""),SECRET_KEY,algorithms=[ALGORITHM])
        if p.get("type")!="refresh": raise ValueError()
        user=obj_or_404(db.get(models.User,int(p["sub"])),"User")
    except Exception: raise HTTPException(401,"Invalid refresh token")
    return {"access_token":create_token(user),"token_type":"bearer"}
@app.get("/auth/me",response_model=schemas.UserOut)
def me(user=Depends(get_current_user)): return user
# Plans CRUD + discovery
@app.get("/plans")
def list_plans(q:str|None=None,min_price:float|None=None,max_price:float|None=None,min_validity:int|None=None,offset:int=Query(0,ge=0),limit:int=Query(20,ge=1,le=100),db:Session=Depends(get_db)):
    cache_key=f"plans:{q}:{min_price}:{max_price}:{min_validity}:{offset}:{limit}"
    cached=get_json(cache_key)
    if cached is not None: return cached
    rows=TelecomService(db).plan_search(q,min_price,max_price,min_validity,offset,limit)
    payload=[{c.name:getattr(row,c.name) for c in row.__table__.columns} for row in rows]
    set_json(cache_key,payload,ttl=60)
    return payload
@app.get("/plans/{item_id}")
def get_plan(item_id:int,db:Session=Depends(get_db)): return obj_or_404(db.get(models.Plan,item_id),"Plan")
@app.post("/plans",status_code=201)
def create_plan(data:schemas.PlanIn,db:Session=Depends(get_db),user=Depends(staff())):
    obj=Repository(db).save(models.Plan(**data.model_dump())); invalidate("plans:"); return obj
@app.put("/plans/{item_id}")
def update_plan(item_id:int,data:schemas.PlanIn,db:Session=Depends(get_db),user=Depends(staff())):
    obj=obj_or_404(db.get(models.Plan,item_id),"Plan")
    for k,v in data.model_dump().items(): setattr(obj,k,v)
    saved=Repository(db).save(obj); invalidate("plans:"); return saved
@app.delete("/plans/{item_id}",status_code=204)
def delete_plan(item_id:int,db:Session=Depends(get_db),user=Depends(admin())):
    obj=obj_or_404(db.get(models.Plan,item_id),"Plan"); Repository(db).delete(obj); invalidate("plans:"); return None
@app.get("/plans/compare")
def compare_plans(ids:str,db:Session=Depends(get_db)):
    try: nums=[int(x) for x in ids.split(",")]
    except ValueError: raise HTTPException(422,"ids must be comma-separated integers")
    if not 2<=len(nums)<=5: raise HTTPException(422,"Compare between 2 and 5 plans")
    return db.scalars(select(models.Plan).where(models.Plan.id.in_(nums))).all()
# circles
@app.post("/circles",status_code=201)
def create_circle(data:schemas.CircleIn,db:Session=Depends(get_db),user=Depends(staff())): return Repository(db).save(models.Circle(**data.model_dump()))
@app.get("/circles")
def list_circles(offset:int=0,limit:int=50,db:Session=Depends(get_db)): return Repository(db).list(models.Circle,offset,limit)
@app.get("/circles/{item_id}")
def get_circle(item_id:int,db:Session=Depends(get_db)): return obj_or_404(db.get(models.Circle,item_id),"Circle")
@app.put("/circles/{item_id}")
def update_circle(item_id:int,data:schemas.CircleIn,db:Session=Depends(get_db),user=Depends(staff())):
    o=obj_or_404(db.get(models.Circle,item_id),"Circle")
    for k,v in data.model_dump().items(): setattr(o,k,v)
    return Repository(db).save(o)
@app.delete("/circles/{item_id}",status_code=204)
def delete_circle(item_id:int,db:Session=Depends(get_db),user=Depends(admin())): Repository(db).delete(obj_or_404(db.get(models.Circle,item_id),"Circle")); return None
# subscribers
@app.post("/subscribers",status_code=201)
def create_subscriber(data:schemas.SubscriberIn,db:Session=Depends(get_db),user=Depends(staff())): return TelecomService(db).create_subscriber(data)
@app.get("/subscribers")
def list_subscribers(q:str|None=None,offset:int=0,limit:int=50,db:Session=Depends(get_db),user=Depends(staff())):
    stmt=select(models.Subscriber)
    if q: stmt=stmt.where(models.Subscriber.full_name.ilike(f"%{q}%"))
    return db.scalars(stmt.offset(offset).limit(min(limit,100))).all()
@app.get("/subscribers/{item_id}")
def get_subscriber(item_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    o=obj_or_404(db.get(models.Subscriber,item_id),"Subscriber")
    if user.role=="subscriber" and o.user_id!=user.id: raise HTTPException(403,"Cannot access another subscriber")
    return o
@app.put("/subscribers/{item_id}")
def update_subscriber(item_id:int,data:schemas.SubscriberIn,db:Session=Depends(get_db),user=Depends(staff())):
    o=obj_or_404(db.get(models.Subscriber,item_id),"Subscriber")
    for k,v in data.model_dump().items(): setattr(o,k,v)
    if o.ported_out: o.status="inactive"
    return Repository(db).save(o)
@app.delete("/subscribers/{item_id}",status_code=204)
def deactivate_subscriber(item_id:int,db:Session=Depends(get_db),user=Depends(staff())):
    o=obj_or_404(db.get(models.Subscriber,item_id),"Subscriber"); o.status="inactive"; return Repository(db).save(o)
# recharge
@app.post("/recharges",status_code=201)
def create_recharge(data:schemas.RechargeIn,db:Session=Depends(get_db),user=Depends(get_current_user)):
    sub=obj_or_404(db.get(models.Subscriber,data.subscriber_id),"Subscriber")
    if user.role=="subscriber" and sub.user_id!=user.id: raise HTTPException(403,"Cannot recharge for another subscriber")
    if not db.get(models.Plan,data.plan_id): raise HTTPException(404,"Plan not found")
    return Repository(db).save(models.Recharge(**data.model_dump()))
@app.get("/recharges")
def list_recharges(subscriber_id:int|None=None,offset:int=0,limit:int=50,db:Session=Depends(get_db),user=Depends(get_current_user)):
    stmt=select(models.Recharge)
    if subscriber_id: stmt=stmt.where(models.Recharge.subscriber_id==subscriber_id)
    if user.role=="subscriber":
        own=db.scalar(select(models.Subscriber.id).where(models.Subscriber.user_id==user.id))
        if not own: return []
        stmt=stmt.where(models.Recharge.subscriber_id==own)
    return db.scalars(stmt.offset(offset).limit(min(limit,100))).all()
# complaints
@app.post("/complaints",status_code=201)
def create_complaint(data:schemas.ComplaintIn,db:Session=Depends(get_db),user=Depends(get_current_user)): return TelecomService(db).create_complaint(data)
@app.get("/complaints")
def list_complaints(status:str|None=None,offset:int=0,limit:int=50,db:Session=Depends(get_db),user=Depends(staff())):
    stmt=select(models.Complaint)
    if status: stmt=stmt.where(models.Complaint.status==status)
    return db.scalars(stmt.offset(offset).limit(min(limit,100))).all()
@app.patch("/complaints/{item_id}/status")
def update_complaint(item_id:int,data:dict,db:Session=Depends(get_db),user=Depends(staff())):
    o=obj_or_404(db.get(models.Complaint,item_id),"Complaint"); status=data.get("status")
    if status not in ("open","in_progress","resolved","closed"): raise HTTPException(422,"Invalid complaint status")
    o.status=status; return Repository(db).save(o)
# usage
@app.post("/usage",status_code=201)
def add_usage(data:schemas.UsageIn,db:Session=Depends(get_db),user=Depends(staff())): return TelecomService(db).create_usage(data)
@app.get("/usage/{subscriber_id}")
def get_usage(subscriber_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    sub=obj_or_404(db.get(models.Subscriber,subscriber_id),"Subscriber")
    if user.role=="subscriber" and sub.user_id!=user.id: raise HTTPException(403,"Cannot access another subscriber")
    return db.scalars(select(models.Usage).where(models.Usage.subscriber_id==subscriber_id)).all()
# subscriptions + plan change history
@app.post("/subscriptions",status_code=201)
def create_subscription(data:schemas.SubscriptionIn,db:Session=Depends(get_db),user=Depends(staff())): return Repository(db).save(models.Subscription(**data.model_dump()))
@app.get("/subscriptions")
def list_subscriptions(subscriber_id:int|None=None,db:Session=Depends(get_db),user=Depends(get_current_user)):
    stmt=select(models.Subscription)
    if subscriber_id: stmt=stmt.where(models.Subscription.subscriber_id==subscriber_id)
    return db.scalars(stmt.limit(100)).all()
@app.post("/plan-changes",status_code=201)
def create_plan_change(data:schemas.ChangeIn,db:Session=Depends(get_db),user=Depends(staff())): return Repository(db).save(models.PlanChange(**data.model_dump()))
@app.get("/plan-changes/{subscriber_id}")
def get_plan_changes(subscriber_id:int,db:Session=Depends(get_db),user=Depends(staff())): return db.scalars(select(models.PlanChange).where(models.PlanChange.subscriber_id==subscriber_id)).all()
