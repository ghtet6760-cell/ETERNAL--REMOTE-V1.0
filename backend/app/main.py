import os
import secrets
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import create_engine, String, Integer, Boolean, DateTime, ForeignKey, select, or_, and_
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./together_watch.db")

# Normalize Render PostgreSQL URLs for psycopg v3
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)
JWT_SECRET = os.getenv("JWT_SECRET")

if not JWT_SECRET:
    JWT_SECRET = secrets.token_urlsafe(48)
    print("WARNING: Temporary JWT secret. Set JWT_SECRET before deployment.")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class Device(Base):
    __tablename__ = "devices"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    name: Mapped[str] = mapped_column(String(80))
    role: Mapped[str] = mapped_column(String(20))

class PairingCode(Base):
    __tablename__ = "pairing_codes"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    device_id: Mapped[int] = mapped_column(ForeignKey("devices.id"))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    used: Mapped[bool] = mapped_column(Boolean, default=False)

class PairingRequest(Base):
    __tablename__ = "pairing_requests"
    id: Mapped[int] = mapped_column(primary_key=True)
    controller_id: Mapped[int] = mapped_column(ForeignKey("devices.id"))
    receiver_id: Mapped[int] = mapped_column(ForeignKey("devices.id"))
    status: Mapped[str] = mapped_column(String(20), default="pending")
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

class DevicePair(Base):
    __tablename__ = "device_pairs"
    id: Mapped[int] = mapped_column(primary_key=True)
    device_a: Mapped[int] = mapped_column(ForeignKey("devices.id"))
    device_b: Mapped[int] = mapped_column(ForeignKey("devices.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class PermissionRequest(Base):
    __tablename__ = "permission_requests"
    id: Mapped[int] = mapped_column(primary_key=True)
    controller_id: Mapped[int] = mapped_column(ForeignKey("devices.id"))
    receiver_id: Mapped[int] = mapped_column(ForeignKey("devices.id"))
    feature: Mapped[str] = mapped_column(String(30))
    status: Mapped[str] = mapped_column(String(20), default="pending")
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

class AccessSession(Base):
    __tablename__ = "access_sessions"
    id: Mapped[int] = mapped_column(primary_key=True)
    request_id: Mapped[int] = mapped_column(ForeignKey("permission_requests.id"))
    active: Mapped[bool] = mapped_column(Boolean, default=True)

Base.metadata.create_all(engine)
app = FastAPI(title="TOGETHER WATCH API", version="1.0.0")
bearer = HTTPBearer()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def utcnow():
    return datetime.now(timezone.utc)

def as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)

def token_for(user_id: int):
    return jwt.encode(
        {"sub": str(user_id), "exp": utcnow() + timedelta(hours=24)},
        JWT_SECRET, algorithm="HS256"
    )

def current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    db: Session = Depends(get_db)
):
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=["HS256"])
        user_id = int(payload["sub"])
    except Exception:
        raise HTTPException(401, "Invalid or expired token")
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(401, "Account not found")
    return user

def own_device(db: Session, device_id: int, user_id: int):
    device = db.get(Device, device_id)
    if not device or device.user_id != user_id:
        raise HTTPException(404, "Device not found")
    return device

def is_paired(db: Session, a: int, b: int):
    return db.scalar(select(DevicePair).where(or_(
        and_(DevicePair.device_a == a, DevicePair.device_b == b),
        and_(DevicePair.device_a == b, DevicePair.device_b == a)
    ))) is not None

class RegisterBody(BaseModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=72)

class LoginBody(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)

class DeviceBody(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    role: str = Field(pattern="^(controller|receiver)$")

class ClaimBody(BaseModel):
    device_id: int
    code: str = Field(min_length=8, max_length=32)

class PairingDecisionBody(BaseModel):
    decision: str = Field(pattern="^(allow|reject)$")

class PermissionBody(BaseModel):
    controller_id: int
    receiver_id: int
    feature: str = Field(pattern="^(screen_share|file_transfer|together_watch)$")

class DecisionBody(BaseModel):
    decision: str = Field(pattern="^(allow|reject)$")

@app.get("/")
def home():
    return {"app": "TOGETHER WATCH", "status": "online"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/auth/register", status_code=201)
def register(body: RegisterBody, db: Session = Depends(get_db)):
    email = body.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "Email already registered")
    hashed = bcrypt.hashpw(body.password.encode(), bcrypt.gensalt()).decode()
    user = User(email=email, password_hash=hashed)
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"user_id": user.id, "email": user.email, "token": token_for(user.id)}

@app.post("/auth/login")
def login(body: LoginBody, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == body.email.lower()))
    if not user or not bcrypt.checkpw(body.password.encode(), user.password_hash.encode()):
        raise HTTPException(401, "Incorrect email or password")
    return {"user_id": user.id, "email": user.email, "token": token_for(user.id)}

@app.post("/devices", status_code=201)
def create_device(body: DeviceBody, user=Depends(current_user), db: Session = Depends(get_db)):
    device = Device(user_id=user.id, name=body.name, role=body.role)
    db.add(device)
    db.commit()
    db.refresh(device)
    return {"device_id": device.id, "name": device.name, "role": device.role}

@app.get("/devices")
def list_devices(user=Depends(current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(Device).where(Device.user_id == user.id)).all()
    return [{"device_id": d.id, "name": d.name, "role": d.role} for d in rows]

@app.post("/pairing/code")
def create_code(device_id: int, user=Depends(current_user), db: Session = Depends(get_db)):
    device = own_device(db, device_id, user.id)
    if device.role != "controller":
        raise HTTPException(400, "Only controller devices can create pairing codes")
    code = secrets.token_urlsafe(12)
    row = PairingCode(
        code=code, device_id=device_id,
        expires_at=utcnow() + timedelta(minutes=5), used=False
    )
    db.add(row)
    db.commit()
    return {"code": code, "expires_in_seconds": 300}

@app.post("/pairing/claim", status_code=201)
def claim_code(body: ClaimBody, user=Depends(current_user), db: Session = Depends(get_db)):
    receiver = own_device(db, body.device_id, user.id)

    if receiver.role != "receiver":
        raise HTTPException(400, "Only receiver devices can claim pairing codes")

    row = db.scalar(select(PairingCode).where(PairingCode.code == body.code))

    if not row or row.used or as_utc(row.expires_at) <= utcnow():
        raise HTTPException(400, "Invalid, expired or used pairing code")

    controller = db.get(Device, row.device_id)
    if not controller or controller.role != "controller":
        raise HTTPException(400, "Invalid controller device")

    if controller.id == receiver.id:
        raise HTTPException(400, "Cannot pair device with itself")

    if is_paired(db, controller.id, receiver.id):
        raise HTTPException(409, "Already paired")

    existing = db.scalar(select(PairingRequest).where(
        PairingRequest.controller_id == controller.id,
        PairingRequest.receiver_id == receiver.id,
        PairingRequest.status == "pending"
    ))

    if existing and as_utc(existing.expires_at) > utcnow():
        raise HTTPException(409, "A pairing request is already pending")

    request = PairingRequest(
        controller_id=controller.id,
        receiver_id=receiver.id,
        status="pending",
        expires_at=utcnow() + timedelta(minutes=5)
    )

    row.used = True
    db.add(request)
    db.commit()
    db.refresh(request)

    return {
        "request_id": request.id,
        "status": "pending",
        "message": "Waiting for receiver approval",
        "expires_in_seconds": 300
    }


@app.get("/pairing/pending/{receiver_id}")
def pairing_pending(
    receiver_id: int,
    user=Depends(current_user),
    db: Session = Depends(get_db)
):
    receiver = own_device(db, receiver_id, user.id)

    if receiver.role != "receiver":
        raise HTTPException(400, "Receiver device required")

    rows = db.scalars(select(PairingRequest).where(
        PairingRequest.receiver_id == receiver_id,
        PairingRequest.status == "pending"
    )).all()

    result = []
    for row in rows:
        if as_utc(row.expires_at) <= utcnow():
            row.status = "expired"
            continue

        controller = db.get(Device, row.controller_id)
        result.append({
            "request_id": row.id,
            "controller_name": controller.name if controller else "Unknown",
            "status": row.status,
            "expires_at": as_utc(row.expires_at).isoformat()
        })

    db.commit()
    return result


@app.post("/pairing/{request_id}/decision")
def pairing_decision(
    request_id: int,
    body: PairingDecisionBody,
    user=Depends(current_user),
    db: Session = Depends(get_db)
):
    request = db.get(PairingRequest, request_id)

    if not request:
        raise HTTPException(404, "Pairing request not found")

    receiver = own_device(db, request.receiver_id, user.id)

    if receiver.role != "receiver":
        raise HTTPException(403, "Receiver approval required")

    if request.status != "pending":
        raise HTTPException(409, "Request already handled")

    if as_utc(request.expires_at) <= utcnow():
        request.status = "expired"
        db.commit()
        raise HTTPException(409, "Pairing request expired")

    controller = db.get(Device, request.controller_id)

    if not controller or controller.role != "controller":
        request.status = "rejected"
        db.commit()
        raise HTTPException(400, "Controller device unavailable")

    if body.decision == "allow":
        if is_paired(db, controller.id, receiver.id):
            request.status = "rejected"
            db.commit()
            raise HTTPException(409, "Devices are already paired")

        a, b = sorted((controller.id, receiver.id))
        db.add(DevicePair(device_a=a, device_b=b))
        request.status = "approved"
    else:
        request.status = "rejected"

    db.commit()

    return {
        "request_id": request.id,
        "status": request.status,
        "device_a": min(controller.id, receiver.id) if body.decision == "allow" else None,
        "device_b": max(controller.id, receiver.id) if body.decision == "allow" else None
    }


@app.post("/permissions/request", status_code=201)
def request_permission(body: PermissionBody, user=Depends(current_user), db: Session = Depends(get_db)):
    controller = own_device(db, body.controller_id, user.id)
    receiver = db.get(Device, body.receiver_id)
    if not receiver:
        raise HTTPException(404, "Receiver not found")
    if controller.role != "controller" or receiver.role != "receiver":
        raise HTTPException(400, "Wrong device roles")
    if not is_paired(db, controller.id, receiver.id):
        raise HTTPException(403, "Devices are not paired")
    row = PermissionRequest(
        controller_id=controller.id, receiver_id=receiver.id,
        feature=body.feature, status="pending",
        expires_at=utcnow() + timedelta(minutes=2)
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"request_id": row.id, "status": "pending", "expires_in_seconds": 120}

@app.get("/permissions/pending/{receiver_id}")
def pending(receiver_id: int, user=Depends(current_user), db: Session = Depends(get_db)):
    own_device(db, receiver_id, user.id)
    rows = db.scalars(select(PermissionRequest).where(
        PermissionRequest.receiver_id == receiver_id,
        PermissionRequest.status == "pending"
    )).all()
    result = []
    for row in rows:
        if as_utc(row.expires_at) <= utcnow():
            row.status = "expired"
        else:
            controller = db.get(Device, row.controller_id)
            result.append({
                "request_id": row.id,
                "controller_name": controller.name,
                "feature": row.feature
            })
    db.commit()
    return result

@app.post("/permissions/{request_id}/decision")
def decide(request_id: int, body: DecisionBody, user=Depends(current_user), db: Session = Depends(get_db)):
    row = db.get(PermissionRequest, request_id)
    if not row:
        raise HTTPException(404, "Request not found")
    own_device(db, row.receiver_id, user.id)
    if row.status != "pending" or as_utc(row.expires_at) <= utcnow():
        row.status = "expired"
        db.commit()
        raise HTTPException(409, "Request expired or already handled")
    row.status = "allowed" if body.decision == "allow" else "rejected"
    session_id = None
    if body.decision == "allow":
        access = AccessSession(request_id=row.id, active=True)
        db.add(access)
        db.flush()
        session_id = access.id
    db.commit()
    return {"request_id": row.id, "status": row.status, "session_id": session_id}

@app.post("/sessions/{session_id}/stop")
def stop_session(session_id: int, user=Depends(current_user), db: Session = Depends(get_db)):
    access = db.get(AccessSession, session_id)
    if not access:
        raise HTTPException(404, "Session not found")
    request = db.get(PermissionRequest, access.request_id)
    own_device(db, request.receiver_id, user.id)
    access.active = False
    request.status = "stopped"
    db.commit()
    return {"session_id": session_id, "status": "stopped"}

@app.get("/sessions/{session_id}")
def session_status(session_id: int, user=Depends(current_user), db: Session = Depends(get_db)):
    access = db.get(AccessSession, session_id)
    if not access:
        raise HTTPException(404, "Session not found")
    request = db.get(PermissionRequest, access.request_id)
    controller = db.get(Device, request.controller_id)
    receiver = db.get(Device, request.receiver_id)
    if user.id not in (controller.user_id, receiver.user_id):
        raise HTTPException(403, "Not authorized")
    return {"session_id": access.id, "active": access.active, "feature": request.feature}
