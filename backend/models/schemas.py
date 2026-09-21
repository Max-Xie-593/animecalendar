from typing import List, Dict, Optional
from pydantic import BaseModel, Field


class AnimeShow(BaseModel):
    id: Optional[int] = None
    title: str
    day: str
    time: str
    end_time: Optional[str] = None
    duration: int = 30
    description: Optional[str] = ""
    genre: Optional[str] = ""
    image_url: Optional[str] = ""
    color_class: Optional[str] = ""
    rating: Optional[float] = None
    mal_url: Optional[str] = "#"
    # Layout calculation properties
    top: Optional[int] = 0
    col_idx: Optional[int] = 0
    max_cols: Optional[int] = 1
    left_pct: Optional[float] = 0.0
    width_pct: Optional[float] = 100.0


class ScheduleResponse(BaseModel):
    year: int
    season: str
    timezone: str
    schedule: Dict[str, List[AnimeShow]]
    daily_max_cols: Dict[str, int]
    total_shows: int


class SeasonInfo(BaseModel):
    year: int
    season: str


class AuthUrlResponse(BaseModel):
    auth_url: str
    code_verifier: str
    state: str


class TokenExchangeRequest(BaseModel):
    code: str
    code_verifier: str
    redirect_uri: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    expires_in: Optional[int] = None
    token_type: Optional[str] = "Bearer"


class UserProfile(BaseModel):
    id: int
    name: str
    picture: Optional[str] = None
