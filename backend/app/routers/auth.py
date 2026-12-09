from fastapi import APIRouter, HTTPException, status

from backend.app.schemas.auth import LoginRequest, LoginResponse
from backend.app.services.auth import create_access_token, verify_password

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    if not verify_password(request.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid password.",
        )
    token = create_access_token(request.username)
    return LoginResponse(
        access_token=token,
        username=request.username,
    )


@router.post("/logout")
async def logout():
    return {"message": "Logged out. Discard the token on the client."}
