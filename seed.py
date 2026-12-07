from app.database import Base,engine,SessionLocal
from app.models import Circle,Plan,User,Subscriber
from app.security import hash_password
Base.metadata.create_all(engine)
db=SessionLocal()
try:
    circle=db.query(Circle).filter_by(code="GJ").first()
    if not circle:
        circle=Circle(name="Gujarat",code="GJ",state="Gujarat"); db.add(circle); db.flush()
    plans=[("Starter 28",199,28,2), ("Smart 56",349,56,2), ("Data Plus 84",599,84,3), ("Annual Saver",1799,365,2)]
    for name,price,validity,data in plans:
        if not db.query(Plan).filter_by(name=name).first(): db.add(Plan(name=name,price=price,validity_days=validity,data_gb=data,voice_minutes=0,sms_count=100,circle_id=circle.id))
    if not db.query(User).filter_by(email="admin@telecom.local").first(): db.add(User(email="admin@telecom.local",password_hash=hash_password("Admin@12345"),role="admin"))
    db.commit(); print("Seed complete. Demo admin: admin@telecom.local / Admin@12345")
finally: db.close()
