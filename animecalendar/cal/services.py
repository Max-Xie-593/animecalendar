import requests
import os
import logging
import secrets
import hashlib
import base64
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from django.utils import timezone as django_timezone
from typing import Text, Dict
from django.conf import settings

logger = logging.getLogger(__name__)


class StringService:
    """
    A service for managing and retrieving localized strings from an XML file.
    Follows a singleton-like pattern with class-level storage.
    """
    _strings = {}
    _initialized = False

    @classmethod
    def initialize(cls):
        """Loads strings from the XML file into the internal dictionary."""
        if cls._initialized:
            return

        xml_path = os.path.join(settings.BASE_DIR, 'cal', 'strings.xml')
        try:
            tree = ET.parse(xml_path)
            root = tree.getroot()
            for string_elem in root.findall('string'):
                string_id = string_elem.get('id')
                # Preserve inner HTML/entities by getting the text directly
                cls._strings[string_id] = string_elem.text or ""
            cls._initialized = True
            logger.info("StringService initialized successfully.")
        except Exception as e:
            logger.error(f"Failed to initialize StringService: {e}")

    @classmethod
    def get_string(cls, string_id):
        """
        Retrieves a string by its ID. Re-initializes the service if it hasn't been yet.

        Args:
            string_id (str): The unique identifier for the string in strings.xml.

        Returns:
            str: The retrieved string or the ID in brackets if not found.
        """
        if not cls._initialized:
            cls.initialize()
        return cls._strings.get(string_id, f"[{string_id}]")

def layout_schedule(shows):
    """
    Processes a list of show dictionaries and organizes them into a weekly schedule
    with layout coordinates for calendar rendering.

    This function handles:
    1. Parsing start times and durations.
    2. Splitting shows that cross over the midnight boundary.
    3. Clustering overlapping events.
    4. Calculating column positions, widths, and pixel offsets for CSS rendering.

    Args:
        shows (list): A list of dictionaries, each containing:
            - 'day' (str): The day of the week (e.g., 'Monday').
            - 'time' (str): The start time in 'HH:MM' format.
            - 'duration' (int): The duration of the show in minutes.

    Returns:
        tuple: A dictionary mapping days to lists of processed shows, and a dictionary
               containing the maximum number of columns needed for each day's layout.
    """
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    schedule = {day: [] for day in days}
    daily_max_cols = {day: 1 for day in days} # Default to 1 col minimum

    # First pass: Parse times and handle overflows
    processed_shows = []
    
    for show in shows:
        if show['day'] not in days:
            continue # Skip invalid days
            
        # Parse start time
        try:
            start_hour, start_minute = map(int, show['time'].split(':'))
        except (ValueError, AttributeError):
            continue # Skip invalid time

        start_total = start_hour * 60 + start_minute
        original_duration = show.get('duration', 30) # Default to 30 mins
        
        # Filter out 0-duration shows
        if original_duration <= 0:
            continue
        
        # Check for midnight crossover
        if start_total + original_duration > 1440:
            # Part 1 stays in 'show'
            part1_duration = 1440 - start_total
            show['duration'] = part1_duration
            
            # Part 2
            part2_duration = original_duration - part1_duration
            current_day_idx = days.index(show['day'])
            next_day = days[(current_day_idx + 1) % 7]
            
            part2 = show.copy()
            part2['day'] = next_day
            part2['time'] = "00:00"
            part2['duration'] = part2_duration
            # Recalculate end time for part 2
            p2_end_total = part2_duration
            p2_end_h = (p2_end_total // 60) % 24
            p2_end_m = p2_end_total % 60
            part2['end_time'] = f"{p2_end_h:02d}:{p2_end_m:02d}"
            part2['top'] = 0
            
            processed_shows.append(part2)

        # Calculate end time for display helper (for the original/truncated show)
        total_minutes = start_total + show['duration']
        end_hour = (total_minutes // 60) % 24
        end_minute = total_minutes % 60
        show['end_time'] = f"{end_hour:02d}:{end_minute:02d}"
        
        # Add helper integer for grid mapping
        show['top'] = start_total
        
        processed_shows.append(show)

    # Populate schedule keys
    for show in processed_shows:
        if show['day'] in schedule:
            schedule[show['day']].append(show)
    
    # Second pass: Layout (clustering and columns)
    for day in schedule:
        schedule[day].sort(key=lambda x: x['top'])
        
        # Clustering algorithm: Group overlapping events
        clusters = []
        if not schedule[day]:
            continue
            
        current_cluster = []
        cluster_end = -1
        
        for show in schedule[day]:
            start = show['top']
            end = start + show['duration']
            
            # If this show starts after the current cluster ends, start a new cluster
            if current_cluster and start >= cluster_end:
                clusters.append(current_cluster)
                current_cluster = []
                cluster_end = -1
            
            current_cluster.append(show)
            cluster_end = max(cluster_end, end)
        
        # Append the last cluster
        if current_cluster:
            clusters.append(current_cluster)
        
        # Process each cluster independently
        for cluster in clusters:
            columns = []
            for show in cluster:
                show_start = show['top']
                show_end = show['top'] + show['duration']
                placed = False
                
                # Try to place in an existing column
                for i, col_end_time in enumerate(columns):
                    if col_end_time <= show_start:
                        columns[i] = show_end
                        show['col'] = i
                        placed = True
                        break
                
                # Create a new column if needed
                if not placed:
                    show['col'] = len(columns)
                    columns.append(show_end)
            
            # Calculate width and left position for items in this cluster
            max_cols = len(columns)
            # Track maximum columns for this day
            if max_cols > daily_max_cols[day]:
                daily_max_cols[day] = max_cols

            width = 100 / max_cols
            for show in cluster:
                show['width'] = width
                show['left'] = show['col'] * width
                
                # Calculate display pixels (5px per minute = 300px per hour)
                PIXELS_PER_MINUTE = 5
                show['top_pos'] = show['top'] * PIXELS_PER_MINUTE
                show['height_px'] = show['duration'] * PIXELS_PER_MINUTE

                # Calculate horizontal pixels (2.5px per minute = 150px per hour)
                # This ensures 30min show (75px) / 105px height = 0.71 ratio, matching typical posters
                HORIZ_PIXELS_PER_MINUTE = 2.5
                show['h_left'] = show['top'] * HORIZ_PIXELS_PER_MINUTE
                show['h_width'] = show['duration'] * HORIZ_PIXELS_PER_MINUTE

    return schedule, daily_max_cols

class MockTVShowService:
    """
    A mock service providing sample TV show data for testing and development purposes.
    """
    @staticmethod
    def get_weekly_schedule():
        """
        Generates and returns a mock weekly schedule with layout data.

        Returns:
            tuple: (schedule, daily_max_cols) as returned by layout_schedule.
        """
        # Mock Data with Duration (in minutes)
        # Time format: HH:MM (24-hour)
        mock_shows = [
            {'title': 'Galactic Explorers', 'day': 'Monday', 'time': '20:00', 'duration': 60, 'description': 'Exploration of deep space.', 'genre': 'Sci-Fi', 'image_url': 'https://placehold.co/600x400/101010/FFFFFF/png?text=Galactic+Explorers'},
            {'title': 'Comedy Central', 'day': 'Monday', 'time': '21:00', 'duration': 30, 'description': 'Stand-up specials.', 'genre': 'Comedy', 'image_url': 'https://placehold.co/600x400/202020/FFFFFF/png?text=Comedy+Central'},
            {'title': 'Tech Trends', 'day': 'Tuesday', 'time': '19:00', 'duration': 45, 'description': 'Latest in technology.', 'genre': 'Documentary', 'image_url': 'https://placehold.co/600x400/303030/FFFFFF/png?text=Tech+Trends'},
            {'title': 'Cooking with Spices', 'day': 'Wednesday', 'time': '18:00', 'duration': 60, 'description': 'Learn to cook spicy food.', 'genre': 'Lifestyle'},
            {'title': 'Mystery Manor', 'day': 'Thursday', 'time': '21:00', 'duration': 60, 'description': 'Who dunnit?', 'genre': 'Mystery'},
            {'title': 'Friday Night Lights', 'day': 'Friday', 'time': '20:00', 'duration': 120, 'description': 'High school football drama.', 'genre': 'Drama'},
            {'title': 'Saturday Morning Cartoons', 'day': 'Saturday', 'time': '09:00', 'duration': 180, 'description': 'Classics for kids.', 'genre': 'Kids'},
            {'title': 'Wildlife Weekly', 'day': 'Sunday', 'time': '19:00', 'duration': 60, 'description': 'Nature documentary.', 'genre': 'Documentary'},
            {'title': 'Late Night Show', 'day': 'Friday', 'time': '23:00', 'duration': 60, 'description': 'Celebrity interviews.', 'genre': 'Talk Show'},
            {'title': 'Morning Yoga', 'day': 'Monday', 'time': '08:00', 'duration': 45, 'description': 'Start your day right.', 'genre': 'Health'},
            {'title': 'News at Noon', 'day': 'Wednesday', 'time': '12:00', 'duration': 30, 'description': 'Global updates.', 'genre': 'News'},
            
            # New Shows
            {'title': 'Cyberpunk Chronicles', 'day': 'Tuesday', 'time': '22:00', 'duration': 60, 'description': 'Dystopian future drama.', 'genre': 'Sci-Fi'},
            {'title': 'Jazz Hour', 'day': 'Sunday', 'time': '11:00', 'duration': 60, 'description': 'Smooth jazz sessions.', 'genre': 'Music'},
            {'title': 'History Unearthed', 'day': 'Thursday', 'time': '15:00', 'duration': 90, 'description': 'Ancient civilizations.', 'genre': 'Documentary'},
            {'title': 'Gardening 101', 'day': 'Saturday', 'time': '14:00', 'duration': 30, 'description': 'Green thumb tips.', 'genre': 'Lifestyle'},
            {'title': 'Indie Game Spotlight', 'day': 'Wednesday', 'time': '20:00', 'duration': 45, 'description': 'Reviewing indie games.', 'genre': 'Gaming'},
            {'title': 'Space cadets', 'day': 'Monday', 'time': '16:00', 'duration': 30, 'description': 'Kids in space.', 'genre': 'Kids'},
            {'title': 'Weekend Wrap-up', 'day': 'Sunday', 'time': '21:00', 'duration': 60, 'description': 'Summary of the weeks events.', 'genre': 'News'},
            {'title': 'Sunrise Symphony', 'day': 'Tuesday', 'time': '06:00', 'duration': 60, 'description': 'Classical start to the day.', 'genre': 'Music'},
            {'title': 'Midnight Horror', 'day': 'Saturday', 'time': '23:30', 'duration': 90, 'description': 'Scary movies.', 'genre': 'Horror'},
            {'title': 'Afternoon Tea', 'day': 'Thursday', 'time': '16:00', 'duration': 60, 'description': 'British drama.', 'genre': 'Drama'},
            {'title': 'Sports Center', 'day': 'Monday', 'time': '18:00', 'duration': 60, 'description': 'Daily sports news.', 'genre': 'Sports'},
            {'title': 'Anime Hour', 'day': 'Friday', 'time': '17:00', 'duration': 60, 'description': 'Latest anime episodes.', 'genre': 'Anime'},
            {'title': 'Travel Diaries', 'day': 'Tuesday', 'time': '10:00', 'duration': 60, 'description': 'Backpacking across Europe.', 'genre': 'Travel'},
            {'title': 'Science for Kids', 'day': 'Wednesday', 'time': '15:30', 'duration': 45, 'description': 'Fun experiments.', 'genre': 'Kids'},
        ]
        return layout_schedule(mock_shows)

class MalService:
    """
    Service for interacting with the MyAnimeList (MAL) API.
    Handles authentication (OAuth2/PKCE), data fetching, and JST-to-local time conversion.
    """
    BASE_URL = 'https://api.myanimelist.net/v2'
    
    @staticmethod
    def get_client_id():
        """
        Retrieves the MAL API Client ID from environment variables.

        Returns:
            str: The Client ID string.
        """
        # Prefer env var, fallback to a placeholder or empty string
        return os.environ.get('MAL_CLIENT_ID', '')

    @staticmethod
    def get_client_secret():
        """
        Retrieves the MAL API Client Secret from environment variables.

        Returns:
            str: The Client Secret string.
        """
        return os.environ.get('MAL_CLIENT_SECRET', '')

    @staticmethod
    def convert_jst_to_local(day_str, time_str):
        """
        Converts a Japanese Standard Time (JST) day and time to the local system time.
        Assumes reference dates in Dec 2025 for consistent day mapping.

        Args:
            day_str (str): JST day of the week (e.g., 'Monday').
            time_str (str): JST time in 'HH:MM' format.

        Returns:
            tuple: (local_day, local_time) as strings.
        """
        try:
            days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            if day_str not in days:
                return day_str, time_str
                
            day_idx = days.index(day_str)
            h, m = map(int, time_str.split(':'))
            
            # Reference: Dec 15 2025 is a Monday
            ref_monday = datetime(2025, 12, 15)
            target_date = ref_monday + timedelta(days=day_idx)
            
            # Construct JST datetime
            # JST is UTC+9 and has no DST
            jst = timezone(timedelta(hours=9))
            dt_jst = target_date.replace(hour=h, minute=m).replace(tzinfo=jst)
            
            # Convert to configured Django Timezone (e.g. America/Chicago)
            dt_local = dt_jst.astimezone(django_timezone.get_current_timezone())
            
            return dt_local.strftime('%A'), dt_local.strftime('%H:%M')
        except Exception as e:
            logger.error(f"Timezone conversion error: {e}")
            return day_str, time_str

    @staticmethod
    def process_nodes(nodes):
        """
        Transforms raw MAL API anime nodes into the internal show dictionary format.
        Handles time conversion, duration rounding, and rating-based color coding.

        Args:
            nodes (list): A list of anime node dictionaries from the MAL API.

        Returns:
            list: A list of processed show dictionaries.
        """
        shows = []
        for node in nodes:
            anime = node.get('node', {})
            broadcast = anime.get('broadcast')
            
            # Skip if no broadcast info available
            if not broadcast or not broadcast.get('day_of_the_week') or not broadcast.get('start_time'):
                continue
                
            # Map MAL day to our format (Title case)
            day_map = {
                'monday': 'Monday', 'tuesday': 'Tuesday', 'wednesday': 'Wednesday',
                'thursday': 'Thursday', 'friday': 'Friday', 'saturday': 'Saturday',
                'sunday': 'Sunday'
            }
            mal_day = broadcast.get('day_of_the_week')
            day = day_map.get(mal_day)
            
            if not day:
                continue
                
            # Convert Duration
            avg_duration_sec = anime.get('average_episode_duration', 0)
            duration_raw = avg_duration_sec // 60 if avg_duration_sec else 30
            
            if duration_raw < 10:
                duration = 0
            elif 10 <= duration_raw <= 20:
                duration = 15
            else:
                # Round up to nearest 15
                # (x + 14) // 15 * 15 performs ceil rounding for integers
                duration = ((duration_raw + 14) // 15) * 15
            
            # Use raw duration if 0 and we want to prevent invisible events? 
            # User said: "For shows less than 10 minutes, round down to 0."
            # If duration is 0, it might disappear from the calendar depending on CSS.
            # But I will follow instructions strictly.
            
            # Genres
            genres = [g['name'] for g in anime.get('genres', [])]
            genre_str = ", ".join(genres)
            
            # Images
            main_picture = anime.get('main_picture', {})
            image_url = main_picture.get('medium') or main_picture.get('large') or ''
            
            # Convert JST to Central
            final_day, final_time = MalService.convert_jst_to_local(day, broadcast.get('start_time'))

            # Status & Rating Logic
            status = anime.get('status', '') # e.g. currently_airing, finished_airing, not_yet_aired
            score_raw = anime.get('mean')
            try:
                score = float(score_raw) if score_raw is not None else None
            except (ValueError, TypeError):
                score = None
            
            color_class = ''
            
            # Priority 1: Rating-based coloring
            if score is not None:
                if score >= 8.0:
                    color_class = 'rating-green'
                elif score >= 6.0:
                    color_class = 'rating-yellow'
                else:
                    color_class = 'rating-red'
            # Priority 2: Status-based fallback
            elif status == 'not_yet_aired':
                color_class = 'rating-blue'

            # Diagnostic logging for Vercel logs
            if score is not None or status == 'not_yet_aired':
                logger.debug(f"Color Mapping: {anime.get('title')} | Score: {score} | Status: {status} | Class: {color_class}")

            show = {
                'title': anime.get('title'),
                'day': final_day,
                'time': final_time,
                'duration': duration,
                'description': anime.get('synopsis', ''),
                'genre': genre_str,
                'image_url': image_url,
                'color_class': color_class,
                'rating': score,
                'mal_url': f"https://myanimelist.net/anime/{anime.get('id')}" if anime.get('id') else '#'
            }
            shows.append(show)
        return shows

    @staticmethod
    def _make_request(endpoint, params=None):
        """
        Helper method to make authenticated GET requests to the MAL API.

        Args:
            endpoint (str): The API endpoint path (e.g., 'anime/season/2026/winter').
            params (dict, optional): Query parameters for the request.

        Returns:
            dict: The JSON response parsed as a dictionary, or empty dict on failure.
        """
        client_id = MalService.get_client_id()
        if not client_id:
            logger.warning("No MAL_CLIENT_ID found.")
            return {}

        headers = {'X-MAL-CLIENT-ID': client_id}
        url = f"{MalService.BASE_URL}/{endpoint}"
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"Error fetching data from MAL ({endpoint}): {e}")
            return {}

    @staticmethod
    def get_seasonal_schedule(year=2026, season='winter'):
        """
        Fetches the anime schedule for a specific season and year.

        Args:
            year (int): The calendar year.
            season (str): The anime season ('winter', 'spring', 'summer', 'fall').

        Returns:
            tuple: (schedule, daily_max_cols) processed for calendar layout.
        """
        fields = "title,broadcast,average_episode_duration,synopsis,genres,main_picture,status,mean"
        endpoint = f"anime/season/{year}/{season}"
        params = {'limit': 500, 'fields': fields}
        
        data = MalService._make_request(endpoint, params)
        shows = MalService.process_nodes(data.get('data', []))
        return layout_schedule(shows)

    @staticmethod
    def get_user_anime_list(username, status='watching'):
        """
        Fetches the anime list for a specific MAL user and filter status.

        Args:
            username (str): The MAL username.
            status (str): The list status to filter by (e.g., 'watching', 'plan_to_watch').

        Returns:
            tuple: (schedule, daily_max_cols) processed for calendar layout.
        """
        # Fetching items based on status, including broadcast info to map to calendar
        fields = "list_status,broadcast,average_episode_duration,synopsis,genres,main_picture,status,mean"
        endpoint = f"users/{username}/animelist"
        params = {'status': status, 'limit': 1000, 'fields': fields}
        
        data = MalService._make_request(endpoint, params)
        shows = MalService.process_nodes(data.get('data', []))
        return layout_schedule(shows)

    @staticmethod
    def generate_verifier():
        """
        Generates a random 128-character code verifier for PKCE authentication.

        Returns:
            str: A URL-safe base64 encoded string.
        """
        # 96 bytes * 1.33 = ~128 chars. Standard PKCE max is 128.
        return secrets.token_urlsafe(96)[:128]

    @staticmethod
    def get_code_challenge(verifier):
        """
        Generates a PKCE code challenge from a code verifier.

        Args:
            verifier (str): The code verifier string.

        Returns:
            str: The SHA256 hashed and URL-safe base64 encoded code challenge.
        """
        hashed = hashlib.sha256(verifier.encode('ascii')).digest()
        return base64.urlsafe_b64encode(hashed).decode('ascii').rstrip('=')

    @staticmethod
    def create_url(prefix_url: Text, query: Dict) -> str:
        """
        Constructs a URL with query parameters.

        Args:
            prefix_url (Text): The base URL.
            query (Dict): A dictionary of query parameters.

        Returns:
            str: The fully constructed URL string.
        """
        url_creator = requests.PreparedRequest()
        url_creator.prepare_url(prefix_url, query)
        return url_creator.url

    @staticmethod
    def get_auth_url(code_challenge, state=None, redirect_uri=None):
        """
        Returns the MyAnimeList OAuth2 authorization URL.

        Args:
            code_challenge (str): The generated PKCE code challenge.
            state (str, optional): Remote state for security.
            redirect_uri (str, optional): The callback URI.

        Returns:
            str: The complete authorization URL.
        """
        client_id = MalService.get_client_id()
        base_url = "https://myanimelist.net/v1/oauth2/authorize"
        
        params = {
            'response_type': 'code',
            'client_id': client_id,
            'code_challenge': code_challenge,
            'code_challenge_method': 'plain',
        }
        
        if state:
            params['state'] = state
        if redirect_uri:
            params['redirect_uri'] = redirect_uri
            
        return MalService.create_url(base_url, params)

    @staticmethod
    def get_token(code, code_verifier, redirect_uri=None):
        """
        Exchanges an authorization code for an access token.

        Args:
            code (str): The authorization code from the callback.
            code_verifier (str): The PKCE code verifier used in the initial request.
            redirect_uri (str, optional): The callback URI used in the initial request.

        Returns:
            dict: The token response containing access_token, refresh_token, etc.
        """
        client_id = MalService.get_client_id()
        client_secret = MalService.get_client_secret()
        
        url = "https://myanimelist.net/v1/oauth2/token"
        data = {
            'client_id': client_id,
            'client_secret': client_secret,
            'code': code,
            'code_verifier': code_verifier,
            'grant_type': 'authorization_code',
            'redirect_uri': redirect_uri,
            'code_challenge': code_verifier,
            'code_challenge_method': 'plain',
        }
        
        # Note: MAL sometimes is strict about content-type
        response = requests.post(url, data=data) 
        response.raise_for_status()
        info = response.json()
        response.close()
        return info

    @staticmethod
    def get_user_info(access_token):
        """
        Fetches the authenticated user's profile information from MAL.

        Args:
            access_token (str): The valid OAuth2 access token.

        Returns:
            dict: The user's profile information.
        """
        url = f"{MalService.BASE_URL}/users/@me"
        headers = {'Authorization': f'Bearer {access_token}'}
        
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        info = response.json()
        response.close()
        return info

    @staticmethod
    def get_current_season():
        """
        Returns the current anime season based on the month, consistent with MAL API.
        Winter: Jan, Feb, Mar
        Spring: Apr, May, Jun
        Summer: Jul, Aug, Sep
        Fall: Oct, Nov, Dec
        """
        month = datetime.now().month
        if month in [1, 2, 3]:
            return 'winter'
        elif month in [4, 5, 6]:
            return 'spring'
        elif month in [7, 8, 9]:
            return 'summer'
        else:
            return 'fall'
