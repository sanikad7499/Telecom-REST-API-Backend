from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional
class Register(BaseModel): email:EmailStr; password:str=Field(min_length=8); role:str="subscriber"
class Login(BaseModel): email:EmailStr; password:str
class UserOut(BaseModel): model_config=ConfigDict(from_attributes=True); id:int; email:str; role:str; is_active:bool
class CircleIn(BaseModel): name:str; code:str; state:str="Gujarat"
class PlanIn(BaseModel): name:str; price:float=Field(gt=0); validity_days:int=Field(gt=0); data_gb:float=Field(ge=0); voice_minutes:int=0; sms_count:int=0; circle_id:Optional[int]=None; is_active:bool=True
class SubscriberIn(BaseModel): mobile:str=Field(min_length=10,max_length=15); full_name:str; circle_id:Optional[int]=None; status:str="active"; ported_out:bool=False
class RechargeIn(BaseModel): subscriber_id:int; plan_id:int; amount:float=Field(gt=0); transaction_ref:str
class ComplaintIn(BaseModel): subscriber_id:int; description:str; channel:str="app"; dedupe_key:Optional[str]=None
class UsageIn(BaseModel): subscriber_id:int; amount:float=Field(gt=0); unit:str="MB"; recorded_at:str
class SubscriptionIn(BaseModel): subscriber_id:int; plan_id:int; start_date:str; end_date:str
class ChangeIn(BaseModel): subscriber_id:int; old_plan_id:Optional[int]=None; new_plan_id:int; reason:str="customer request"
