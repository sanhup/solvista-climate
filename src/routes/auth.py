from fastapi import APIRouter
from fastapi.responses import RedirectResponse
from services.auth import get_auth_url_with_pkce, handle_auth_callback

router = APIRouter()

@router.get("/login")
def login():
    return RedirectResponse(get_auth_url_with_pkce())
    
@router.get("/callback")
async def callback(code: str, state: str):
    return await handle_auth_callback(code, state)