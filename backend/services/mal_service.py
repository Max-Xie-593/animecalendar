import os
import logging
import secrets
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from typing import List, Dict, Tuple, Optional, Any
import httpx
try:
    from .layout_service import layout_schedule, DAYS_OF_WEEK
except ImportError:
    try:
        from services.layout_service import layout_schedule, DAYS_OF_WEEK
    except ImportError:
        from backend.services.layout_service import layout_schedule, DAYS_OF_WEEK

logger = logging.getLogger(__name__)


class MalService:
    BASE_URL = "https://api.myanimelist.net/v2"
    AUTH_URL = "https://myanimelist.net/v1/oauth2/authorize"
    TOKEN_URL = "https://myanimelist.net/v1/oauth2/token"

    @staticmethod
    def get_client_id() -> str:
        return os.environ.get("MAL_CLIENT_ID", "")

    @staticmethod
    def get_client_secret() -> str:
        return os.environ.get("MAL_CLIENT_SECRET", "")

    @staticmethod
    def get_current_season() -> Tuple[int, str]:
        now = datetime.now()
        month = now.month
        year = now.year
        if month in [1, 2, 3]:
            season = "winter"
        elif month in [4, 5, 6]:
            season = "spring"
        elif month in [7, 8, 9]:
            season = "summer"
        else:
            season = "fall"
        return year, season

    @staticmethod
    def convert_jst_to_local(
        day_str: str, time_str: str, target_timezone_name: Optional[str] = None
    ) -> Tuple[str, str]:
        """
        Converts Japanese Standard Time (JST / UTC+9) day and time to the specified
        target timezone (e.g., 'America/Chicago', 'America/New_York', 'UTC').
        """
        try:
            if day_str not in DAYS_OF_WEEK:
                return day_str, time_str

            day_idx = DAYS_OF_WEEK.index(day_str)
            h, m = map(int, time_str.split(":"))

            # Reference Monday: Dec 15, 2025
            ref_monday = datetime(2025, 12, 15)
            target_date = ref_monday + timedelta(days=day_idx)

            # JST is UTC+9
            jst_tz = timezone(timedelta(hours=9))
            dt_jst = target_date.replace(hour=h, minute=m).replace(tzinfo=jst_tz)

            # Resolve target timezone
            tz_to_use: ZoneInfo
            if target_timezone_name:
                try:
                    tz_to_use = ZoneInfo(target_timezone_name)
                except Exception:
                    tz_to_use = ZoneInfo("UTC")
            else:
                tz_to_use = ZoneInfo("America/Chicago")

            dt_local = dt_jst.astimezone(tz_to_use)
            return dt_local.strftime("%A"), dt_local.strftime("%H:%M")
        except Exception as e:
            logger.error(f"Timezone conversion error: {e}")
            return day_str, time_str

    @classmethod
    def process_nodes(
        cls, nodes: List[Dict[str, Any]], target_timezone: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Transforms raw MAL API anime nodes into the internal show dictionary format.
        """
        shows = []
        day_map = {
            "monday": "Monday",
            "tuesday": "Tuesday",
            "wednesday": "Wednesday",
            "thursday": "Thursday",
            "friday": "Friday",
            "saturday": "Saturday",
            "sunday": "Sunday",
        }

        for node_wrapper in nodes:
            anime = node_wrapper.get("node", {})
            broadcast = anime.get("broadcast")

            if not broadcast or not broadcast.get("day_of_the_week") or not broadcast.get("start_time"):
                continue

            mal_day = broadcast.get("day_of_the_week", "").lower()
            day = day_map.get(mal_day)
            if not day:
                continue

            # Compute duration
            avg_duration_sec = anime.get("average_episode_duration", 0)
            duration_raw = avg_duration_sec // 60 if avg_duration_sec else 30

            if duration_raw < 10:
                duration = 0
            elif 10 <= duration_raw <= 20:
                duration = 15
            else:
                duration = ((duration_raw + 14) // 15) * 15

            # Extract genres
            genres = [g.get("name") for g in anime.get("genres", []) if g.get("name")]
            genre_str = ", ".join(genres)

            # Main image
            main_pic = anime.get("main_picture", {})
            image_url = main_pic.get("large") or main_pic.get("medium") or ""

            # Timezone conversion
            final_day, final_time = cls.convert_jst_to_local(
                day, broadcast.get("start_time", "00:00"), target_timezone
            )

            # Score & Rating color
            score_raw = anime.get("mean")
            score = None
            if score_raw is not None:
                try:
                    score = float(score_raw)
                except (ValueError, TypeError):
                    score = None

            status = anime.get("status", "")
            if score is not None:
                if score >= 8.0:
                    color_class = "rating-green"
                elif score >= 6.0:
                    color_class = "rating-yellow"
                else:
                    color_class = "rating-red"
            elif status == "not_yet_aired":
                color_class = "rating-blue"
            else:
                color_class = "rating-blue"

            anime_id = anime.get("id")
            show = {
                "id": anime_id,
                "title": anime.get("title", "Untitled"),
                "day": final_day,
                "time": final_time,
                "duration": duration,
                "description": anime.get("synopsis", ""),
                "genre": genre_str,
                "image_url": image_url,
                "color_class": color_class,
                "rating": score,
                "mal_url": f"https://myanimelist.net/anime/{anime_id}" if anime_id else "#",
            }
            shows.append(show)

        return shows

    @classmethod
    async def get_seasonal_schedule(
        cls, year: int, season: str, target_timezone: Optional[str] = None
    ) -> Tuple[Dict[str, List[Any]], Dict[str, int], int]:
        client_id = cls.get_client_id()
        endpoint = f"anime/season/{year}/{season.lower()}"
        params = {
            "limit": 500,
            "fields": "id,title,main_picture,start_date,end_date,synopsis,mean,rank,popularity,genres,status,broadcast,average_episode_duration",
        }

        # Fallback to mock data if no client ID is configured (e.g. initial dev setup)
        if not client_id:
            logger.warning("MAL_CLIENT_ID not set. Using mock seasonal schedule.")
            raw_shows = cls.get_mock_shows(season.lower())
            schedule, max_cols = layout_schedule(raw_shows)
            total = sum(len(shows) for shows in schedule.values())
            return schedule, max_cols, total

        url = f"{cls.BASE_URL}/{endpoint}"
        headers = {"X-MAL-CLIENT-ID": client_id}

        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, params=params, headers=headers)
            resp.raise_for_status()
            data = resp.json()

        nodes = data.get("data", [])
        shows = cls.process_nodes(nodes, target_timezone)
        schedule, max_cols = layout_schedule(shows)
        total = sum(len(s) for s in schedule.values())
        return schedule, max_cols, total

    @classmethod
    async def get_user_anime_list(
        cls,
        access_token: str,
        username: str,
        status: str = "watching",
        target_timezone: Optional[str] = None,
    ) -> Tuple[Dict[str, List[Any]], Dict[str, int], int]:
        endpoint = f"users/{username}/animelist"
        params = {
            "status": status,
            "limit": 500,
            "fields": "id,title,main_picture,synopsis,mean,genres,status,broadcast,average_episode_duration",
        }
        url = f"{cls.BASE_URL}/{endpoint}"
        headers = {"Authorization": f"Bearer {access_token}"}

        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, params=params, headers=headers)
            resp.raise_for_status()
            data = resp.json()

        nodes = data.get("data", [])
        shows = cls.process_nodes(nodes, target_timezone)
        schedule, max_cols = layout_schedule(shows)
        total = sum(len(s) for s in schedule.values())
        return schedule, max_cols, total

    @classmethod
    def generate_auth_url(cls, redirect_uri: str) -> Tuple[str, str, str]:
        verifier = secrets.token_urlsafe(50)[:128]
        challenge = verifier  # MAL supports plain code_challenge == code_verifier
        state = secrets.token_urlsafe(16)
        client_id = cls.get_client_id()

        params = {
            "response_type": "code",
            "client_id": client_id,
            "code_challenge": challenge,
            "code_challenge_method": "plain",
            "state": state,
            "redirect_uri": redirect_uri,
        }
        from urllib.parse import urlencode

        auth_url = f"{cls.AUTH_URL}?{urlencode(params)}"
        return auth_url, verifier, state

    @classmethod
    async def exchange_token(
        cls, code: str, code_verifier: str, redirect_uri: str
    ) -> Dict[str, Any]:
        data = {
            "client_id": cls.get_client_id(),
            "client_secret": cls.get_client_secret(),
            "grant_type": "authorization_code",
            "code": code,
            "code_verifier": code_verifier,
            "redirect_uri": redirect_uri,
        }
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(cls.TOKEN_URL, data=data)
            resp.raise_for_status()
            return resp.json()

    @classmethod
    async def get_user_profile(cls, access_token: str) -> Dict[str, Any]:
        headers = {"Authorization": f"Bearer {access_token}"}
        url = f"{cls.BASE_URL}/users/@me"
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, headers=headers)
            resp.raise_for_status()
            return resp.json()

    @staticmethod
    def get_mock_shows(season: str = "summer") -> List[Dict[str, Any]]:
        """Provides rich sample anime data for development when MAL API is unconfigured."""
        season_normalized = season.lower()

        if season_normalized == "winter":
            return [
                {
                    "id": 1,
                    "title": "Winter's Edge: Frostborn",
                    "day": "Monday",
                    "time": "22:30",
                    "duration": 30,
                    "description": "Two wanderers cross the icy northern valleys in search of ancient forgotten magic.",
                    "genre": "Fantasy, Drama",
                    "image_url": "https://images.unsplash.com/photo-1534447677768-be436bb09401?w=500&auto=format&fit=crop&q=60",
                    "color_class": "rating-green",
                    "rating": 8.42,
                    "mal_url": "https://myanimelist.net",
                },
                {
                    "id": 2,
                    "title": "Snowfall Chronicles",
                    "day": "Tuesday",
                    "time": "20:00",
                    "duration": 30,
                    "description": "High school students navigate friendship, art club, and winter festivals.",
                    "genre": "Slice of Life, Romance",
                    "image_url": "https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=500&auto=format&fit=crop&q=60",
                    "color_class": "rating-yellow",
                    "rating": 7.42,
                    "mal_url": "https://myanimelist.net",
                },
                {
                    "id": 3,
                    "title": "Glacial Vanguard",
                    "day": "Wednesday",
                    "time": "21:30",
                    "duration": 30,
                    "description": "Elite pilots patrol the sub-zero arctic defense perimeter.",
                    "genre": "Action, Sci-Fi",
                    "image_url": "https://images.unsplash.com/photo-1578632767115-351597cf2477?w=500&auto=format&fit=crop&q=60",
                    "color_class": "rating-green",
                    "rating": 8.15,
                    "mal_url": "https://myanimelist.net",
                },
                {
                    "id": 4,
                    "title": "Frostfire Academy",
                    "day": "Thursday",
                    "time": "19:00",
                    "duration": 45,
                    "description": "Apprentice mages master conflicting elemental spells in the snow.",
                    "genre": "Magic, School",
                    "image_url": "https://images.unsplash.com/photo-1607604276583-eef5d076aa5f?w=500&auto=format&fit=crop&q=60",
                    "color_class": "rating-green",
                    "rating": 8.05,
                    "mal_url": "https://myanimelist.net",
                },
                {
                    "id": 5,
                    "title": "Sub-Zero Detective",
                    "day": "Saturday",
                    "time": "22:30",
                    "duration": 45,
                    "description": "Unraveling supernatural disappearances amidst a blizzard in Hokkaido.",
                    "genre": "Mystery, Supernatural",
                    "image_url": "https://images.unsplash.com/photo-1514565131-fce0801e5785?w=500&auto=format&fit=crop&q=60",
                    "color_class": "rating-green",
                    "rating": 8.52,
                    "mal_url": "https://myanimelist.net",
                },
            ]

        elif season_normalized == "spring":
            return [
                {
                    "id": 11,
                    "title": "Cherry Blossom Melody",
                    "day": "Monday",
                    "time": "20:00",
                    "duration": 30,
                    "description": "A musical romance blossoming under the spring petals of neo-Tokyo.",
                    "genre": "Romance, Music",
                    "image_url": "https://images.unsplash.com/photo-1522383225653-ed111181a951?w=500&auto=format&fit=crop&q=60",
                    "color_class": "rating-green",
                    "rating": 8.35,
                    "mal_url": "https://myanimelist.net",
                },
                {
                    "id": 12,
                    "title": "Verdant Skies",
                    "day": "Wednesday",
                    "time": "21:00",
                    "duration": 30,
                    "description": "Airship explorers discover floating islands rich in springtime crystals.",
                    "genre": "Adventure, Fantasy",
                    "image_url": "https://images.unsplash.com/photo-1578632767115-351597cf2477?w=500&auto=format&fit=crop&q=60",
                    "color_class": "rating-green",
                    "rating": 8.12,
                    "mal_url": "https://myanimelist.net",
                },
                {
                    "id": 13,
                    "title": "Awakening Flora",
                    "day": "Friday",
                    "time": "19:30",
                    "duration": 30,
                    "description": "Botanical guardians defend enchanted ancient forests.",
                    "genre": "Supernatural, Action",
                    "image_url": "https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=500&auto=format&fit=crop&q=60",
                    "color_class": "rating-yellow",
                    "rating": 7.50,
                    "mal_url": "https://myanimelist.net",
                },
            ]

        elif season_normalized == "fall":
            return [
                {
                    "id": 21,
                    "title": "Autumn Twilight",
                    "day": "Tuesday",
                    "time": "21:30",
                    "duration": 30,
                    "description": "Spirits wander through golden maple forests at the turning of the year.",
                    "genre": "Supernatural, Drama",
                    "image_url": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=500&auto=format&fit=crop&q=60",
                    "color_class": "rating-green",
                    "rating": 8.28,
                    "mal_url": "https://myanimelist.net",
                },
                {
                    "id": 22,
                    "title": "Crimson Leaves & Steel",
                    "day": "Thursday",
                    "time": "20:00",
                    "duration": 45,
                    "description": "A wandering swordsman arrives at a besieged mountain shrine in October.",
                    "genre": "Action, Historical",
                    "image_url": "https://images.unsplash.com/photo-1514565131-fce0801e5785?w=500&auto=format&fit=crop&q=60",
                    "color_class": "rating-green",
                    "rating": 8.65,
                    "mal_url": "https://myanimelist.net",
                },
            ]

        # Default to Summer
        return [
            {
                "id": 31,
                "title": "Summer Horizon: Azure Coast",
                "day": "Monday",
                "time": "20:00",
                "duration": 30,
                "description": "Beach lifeguards uncover an underwater civilization off the coast of Okinawa.",
                "genre": "Sci-Fi, Adventure",
                "image_url": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=500&auto=format&fit=crop&q=60",
                "color_class": "rating-green",
                "rating": 8.55,
                "mal_url": "https://myanimelist.net",
            },
            {
                "id": 32,
                "title": "Sunlit Academy: Midsummer",
                "day": "Tuesday",
                "time": "21:00",
                "duration": 30,
                "description": "Intense track and swimming championships during summer vacation training camp.",
                "genre": "Sports, School",
                "image_url": "https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=500&auto=format&fit=crop&q=60",
                "color_class": "rating-green",
                "rating": 8.10,
                "mal_url": "https://myanimelist.net",
            },
            {
                "id": 33,
                "title": "Solar Flare Mecha: Overdrive",
                "day": "Wednesday",
                "time": "22:30",
                "duration": 30,
                "description": "Harnessing solar flares to power prototype orbit defense mecha.",
                "genre": "Mecha, Action",
                "image_url": "https://images.unsplash.com/photo-1578632767115-351597cf2477?w=500&auto=format&fit=crop&q=60",
                "color_class": "rating-green",
                "rating": 8.45,
                "mal_url": "https://myanimelist.net",
            },
            {
                "id": 34,
                "title": "Tropical Beat Cafe",
                "day": "Thursday",
                "time": "19:00",
                "duration": 30,
                "description": "A seaside cafe where aspiring musicians and DJs gather on summer nights.",
                "genre": "Comedy, Slice of Life",
                "image_url": "https://images.unsplash.com/photo-1534447677768-be436bb09401?w=500&auto=format&fit=crop&q=60",
                "color_class": "rating-yellow",
                "rating": 7.35,
                "mal_url": "https://myanimelist.net",
            },
            {
                "id": 35,
                "title": "Midsummer Festival Mystery",
                "day": "Friday",
                "time": "21:30",
                "duration": 45,
                "description": "Yokai masquerade among festival goers during the hottest night of August.",
                "genre": "Supernatural, Mystery",
                "image_url": "https://images.unsplash.com/photo-1514565131-fce0801e5785?w=500&auto=format&fit=crop&q=60",
                "color_class": "rating-green",
                "rating": 8.30,
                "mal_url": "https://myanimelist.net",
            },
            {
                "id": 36,
                "title": "Stardust Echoes: Summer Special",
                "day": "Saturday",
                "time": "22:00",
                "duration": 30,
                "description": "The crew visits an oceanic pleasure station across the galaxy.",
                "genre": "Sci-Fi, Special",
                "image_url": "https://images.unsplash.com/photo-1607604276583-eef5d076aa5f?w=500&auto=format&fit=crop&q=60",
                "color_class": "rating-yellow",
                "rating": 7.80,
                "mal_url": "https://myanimelist.net",
            },
            {
                "id": 37,
                "title": "Autumn Countdown",
                "day": "Sunday",
                "time": "18:00",
                "duration": 30,
                "description": "Preview of the upcoming fall lineup and interviews with voice actors.",
                "genre": "Special",
                "image_url": "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=500&auto=format&fit=crop&q=60",
                "color_class": "rating-blue",
                "rating": None,
                "mal_url": "https://myanimelist.net",
            },
        ]
