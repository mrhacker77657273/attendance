import uuid
from fastapi import APIRouter, HTTPException

try:
    from backend.models.schemas import AdminRegister, AdminLogin, Token
    from backend.config.local_storage import get_db, ADMINS_COLLECTION
    from backend.utils.security import hash_password, verify_password, create_access_token
except ModuleNotFoundError:
    from models.schemas import AdminRegister, AdminLogin, Token
    from config.local_storage import get_db, ADMINS_COLLECTION
    from utils.security import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=Token)
def register_admin(payload: AdminRegister):
    db = get_db()
    existing = db.collection(ADMINS_COLLECTION).where("email", "==", payload.email).limit(1).stream()
    if len(list(existing)) > 0:
        raise HTTPException(status_code=400, detail="An admin with this email already exists")

    admin_id = str(uuid.uuid4())
    db.collection(ADMINS_COLLECTION).document(admin_id).set({
        "id": admin_id,
        "name": payload.name,
        "email": payload.email,
        "password_hash": hash_password(payload.password),
    })

    token = create_access_token({"sub": payload.email, "uid": admin_id})
    return Token(access_token=token)


@router.post("/login", response_model=Token)
def login_admin(payload: AdminLogin):
    db = get_db()
    docs = list(db.collection(ADMINS_COLLECTION).where("email", "==", payload.email).limit(1).stream())
    if not docs:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    admin = docs[0].to_dict()
    if not verify_password(payload.password, admin["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": admin["email"], "uid": admin["id"]})
    return Token(access_token=token)
