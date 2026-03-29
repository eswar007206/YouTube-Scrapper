from fastapi import APIRouter
from pydantic import BaseModel
from typing import List
import httpx

router = APIRouter()

class ValidateKeyRequest(BaseModel):
    api_key: str

class ValidateKeysRequest(BaseModel):
    api_keys: List[str]

class KeyValidationResult(BaseModel):
    api_key: str
    is_valid: bool
    error: str | None = None

@router.post("/validate-key")
async def validate_single_key(req: ValidateKeyRequest):
    """Validate a single YouTube Data API key"""
    result = await _validate_key(req.api_key)
    return result

@router.post("/validate-keys")
async def validate_multiple_keys(req: ValidateKeysRequest):
    """Validate multiple YouTube Data API keys"""
    results = []
    for key in req.api_keys:
        result = await _validate_key(key)
        results.append(result)
    return {"results": results}

async def _validate_key(api_key: str) -> KeyValidationResult:
    """
    Validate a YouTube Data API key by making a minimal API call.
    Uses the videos.list endpoint with a known video ID.
    """
    if not api_key or not api_key.strip():
        return KeyValidationResult(
            api_key=api_key,
            is_valid=False,
            error="APIキーが空です"
        )
    
    try:
        async with httpx.AsyncClient() as client:
            # Use a minimal quota cost call - videos.list with part=id costs only 1 unit
            response = await client.get(
                "https://www.googleapis.com/youtube/v3/videos",
                params={
                    "part": "id",
                    "id": "dQw4w9WgXcQ",  # Rick Astley - Never Gonna Give You Up
                    "key": api_key.strip()
                },
                timeout=10.0
            )
            
            if response.status_code == 200:
                return KeyValidationResult(
                    api_key=_mask_key(api_key),
                    is_valid=True,
                    error=None
                )
            elif response.status_code == 400:
                error_data = response.json()
                error_msg = error_data.get("error", {}).get("message", "無効なリクエスト")
                return KeyValidationResult(
                    api_key=_mask_key(api_key),
                    is_valid=False,
                    error=f"APIキーが無効です: {error_msg}"
                )
            elif response.status_code == 403:
                error_data = response.json()
                error_msg = error_data.get("error", {}).get("message", "アクセス拒否")
                # Check if it's a quota issue or invalid key
                if "quota" in error_msg.lower():
                    return KeyValidationResult(
                        api_key=_mask_key(api_key),
                        is_valid=True,  # Key is valid but quota exceeded
                        error="クォータ制限に達しています"
                    )
                return KeyValidationResult(
                    api_key=_mask_key(api_key),
                    is_valid=False,
                    error=f"アクセス拒否: {error_msg}"
                )
            else:
                return KeyValidationResult(
                    api_key=_mask_key(api_key),
                    is_valid=False,
                    error=f"APIエラー (ステータス: {response.status_code})"
                )
                
    except httpx.TimeoutException:
        return KeyValidationResult(
            api_key=_mask_key(api_key),
            is_valid=False,
            error="タイムアウト - ネットワーク接続を確認してください"
        )
    except Exception as e:
        return KeyValidationResult(
            api_key=_mask_key(api_key),
            is_valid=False,
            error=f"検証エラー: {str(e)}"
        )

def _mask_key(key: str) -> str:
    """Mask the API key for safe logging/display"""
    if len(key) <= 8:
        return "****"
    return f"{key[:4]}...{key[-4:]}"
