import os
import sys
import logging
from typing import Optional
from fastapi import FastAPI, Query, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Ensure backend directory is in sys.path
backend_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(backend_dir)
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

load_dotenv(os.path.join(backend_dir, ".env"))
load_dotenv(os.path.join(root_dir, ".env"))
load_dotenv()

try:
    from models.schemas import (
        ScheduleResponse,
        SeasonInfo,
        AuthUrlResponse,
        TokenExchangeRequest,
        TokenResponse,
        UserProfile,
    )
    from services.mal_service import MalService
except ImportError:
    from backend.models.schemas import (
        ScheduleResponse,
        SeasonInfo,
        AuthUrlResponse,
        TokenExchangeRequest,
        TokenResponse,
        UserProfile,
    )
    from backend.services.mal_service import MalService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AnimeCalendar API",
    description="FastAPI service for AnimeCalendar schedules and MyAnimeList integration",
    version="2.0.0",
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins in development and Vercel edge deployment
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "service": "AnimeCalendar FastAPI",
        "docs": "/docs",
    }


@app.get("/api/season/current", response_model=SeasonInfo)
def get_current_season():
    year, season = MalService.get_current_season()
    return SeasonInfo(year=year, season=season)


@app.get("/api/schedule/seasonal", response_model=ScheduleResponse)
async def get_seasonal_schedule(
    year: Optional[int] = Query(None, description="Year (e.g. 2026)"),
    season: Optional[str] = Query(None, description="Season (winter, spring, summer, fall)"),
    timezone: Optional[str] = Query(None, description="Target timezone name (e.g. America/Chicago)"),
):
    cur_year, cur_season = MalService.get_current_season()
    target_year = year if year is not None else cur_year
    target_season = season if season else cur_season

    try:
        schedule, max_cols, total = await MalService.get_seasonal_schedule(
            year=target_year, season=target_season, target_timezone=timezone
        )
        return ScheduleResponse(
            year=target_year,
            season=target_season,
            timezone=timezone or "America/Chicago",
            schedule=schedule,
            daily_max_cols=max_cols,
            total_shows=total,
        )
    except Exception as e:
        logger.error(f"Error fetching seasonal schedule: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/auth/login", response_model=AuthUrlResponse)
def get_auth_url(redirect_uri: str = Query(..., description="Frontend callback redirect URI")):
    try:
        auth_url, verifier, state = MalService.generate_auth_url(redirect_uri=redirect_uri)
        return AuthUrlResponse(
            auth_url=auth_url,
            code_verifier=verifier,
            state=state,
        )
    except Exception as e:
        logger.error(f"Error generating auth URL: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/auth/token", response_model=TokenResponse)
async def exchange_token(payload: TokenExchangeRequest):
    try:
        token_data = await MalService.exchange_token(
            code=payload.code,
            code_verifier=payload.code_verifier,
            redirect_uri=payload.redirect_uri,
        )
        return TokenResponse(
            access_token=token_data.get("access_token", ""),
            refresh_token=token_data.get("refresh_token"),
            expires_in=token_data.get("expires_in"),
            token_type=token_data.get("token_type", "Bearer"),
        )
    except Exception as e:
        logger.error(f"Error exchanging token: {e}")
        raise HTTPException(status_code=400, detail=f"Token exchange failed: {e}")


@app.get("/api/auth/user", response_model=UserProfile)
async def get_user_profile(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")

    token = authorization.split(" ")[1]
    try:
        user_info = await MalService.get_user_profile(token)
        return UserProfile(
            id=user_info.get("id"),
            name=user_info.get("name"),
            picture=user_info.get("picture"),
        )
    except Exception as e:
        logger.error(f"Error fetching user profile: {e}")
        raise HTTPException(status_code=401, detail=f"Invalid token: {e}")


@app.get("/api/schedule/user", response_model=ScheduleResponse)
async def get_user_schedule(
    username: str = Query(..., description="MyAnimeList username"),
    status: str = Query("watching", description="Watchlist status: 'watching' or 'plan_to_watch'"),
    timezone: Optional[str] = Query(None, description="Target timezone name"),
    authorization: Optional[str] = Header(None),
):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")

    token = authorization.split(" ")[1]
    cur_year, cur_season = MalService.get_current_season()

    try:
        schedule, max_cols, total = await MalService.get_user_anime_list(
            access_token=token,
            username=username,
            status=status,
            target_timezone=timezone,
        )
        return ScheduleResponse(
            year=cur_year,
            season=cur_season,
            timezone=timezone or "America/Chicago",
            schedule=schedule,
            daily_max_cols=max_cols,
            total_shows=total,
        )
    except Exception as e:
        logger.error(f"Error fetching user schedule: {e}")
        raise HTTPException(status_code=500, detail=str(e))
