from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import select
from .config import settings, cors_list
from .database import Base, engine, get_db
from .models import User
from .schemas import RegisterIn, LoginIn, TokenOut, UserOut, DomainIn
from .security import hash_password, verify_password, create_token, token_subject
from . import tools

Base.metadata.create_all(bind=engine)
app = FastAPI(title="securityforsec API", version="1.0.0",
              description="Ferramentas OSINT públicas e verificações defensivas.")
app.add_middleware(CORSMiddleware, allow_origins=cors_list(), allow_credentials=True,
                   allow_methods=["GET", "POST"], allow_headers=["Authorization", "Content-Type"])
bearer = HTTPBearer(auto_error=False)

def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
                 db: Session = Depends(get_db)) -> User:
    if not credentials:
        raise HTTPException(401, "Faça login para continuar.")
    subject = token_subject(credentials.credentials)
    if not subject:
        raise HTTPException(401, "Sessão inválida ou expirada.")
    user = db.get(User, int(subject))
    if not user or not user.active:
        raise HTTPException(401, "Conta indisponível.")
    return user

@app.get("/health")
def health():
    return {"status": "ok", "service": "securityforsec"}

@app.post("/auth/register", response_model=TokenOut, status_code=201)
def register(payload: RegisterIn, db: Session = Depends(get_db)):
    email = str(payload.email).lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "Este e-mail já está cadastrado.")
    role = "admin" if email == settings.admin_email.lower() else "user"
    user = User(name=payload.name.strip(), email=email,
                password_hash=hash_password(payload.password), role=role)
    db.add(user); db.commit(); db.refresh(user)
    return {"access_token": create_token(str(user.id)), "user": user}

@app.post("/auth/login", response_model=TokenOut)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == str(payload.email).lower()))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "E-mail ou senha incorretos.")
    if not user.active:
        raise HTTPException(403, "Conta desativada.")
    return {"access_token": create_token(str(user.id)), "user": user}

@app.get("/auth/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return user

@app.get("/admin/users", response_model=list[UserOut])
def users(user: User = Depends(current_user), db: Session = Depends(get_db)):
    if user.role != "admin":
        raise HTTPException(403, "Acesso restrito ao administrador.")
    return list(db.scalars(select(User).order_by(User.id.desc()).limit(200)))

@app.post("/tools/dns")
def dns(payload: DomainIn, user: User = Depends(current_user)):
    try: return tools.dns_lookup(payload.domain)
    except ValueError as exc: raise HTTPException(400, str(exc))

@app.post("/tools/tls")
def tls(payload: DomainIn, user: User = Depends(current_user)):
    try: return tools.tls_check(payload.domain)
    except ValueError as exc: raise HTTPException(400, str(exc))

@app.post("/tools/ip")
def ip(payload: dict, user: User = Depends(current_user)):
    try: return tools.ip_info(str(payload.get("ip", "")))
    except ValueError as exc: raise HTTPException(400, str(exc))
