from fastapi import APIRouter
router = APIRouter()
@router.get("/v1/decisions")
def list_decisions(): return []
