from django.shortcuts import render, redirect
from django.urls import reverse
from django.views import generic, View
from django.contrib import messages
from .services import MockTVShowService, MalService, StringService
import logging
import secrets
import requests

from datetime import datetime

logger = logging.getLogger(__name__)


def add_filter_flags_to_context(context, status=None, season=None):
    """
    Adds boolean flags for anime status and seasonal filters to the template context.
    These flags simplify conditional rendering in templates.

    Args:
        context (dict): The current template context.
        status (str, optional): The filter status (e.g., 'watching').
        season (str, optional): The current season (e.g., 'winter').

    Returns:
        dict: The updated context with added boolean flags.
    """
    if status:
        context['is_watching'] = status == 'watching'
        context['is_plan_to_watch'] = status == 'plan_to_watch'
    
    if season:
        context['is_winter'] = season == 'winter'
        context['is_spring'] = season == 'spring'
        context['is_summer'] = season == 'summer'
        context['is_fall'] = season == 'fall'
    return context

class MALLoginView(View):
    """
    Initiates the MyAnimeList OAuth2 authentication flow.
    Generates a PKCE code verifier and challenge, then redirects the user to MAL.
    """
    def get(self, request):
        # 1. Generate verifier and state
        verifier = MalService.generate_verifier()
        state = secrets.token_urlsafe(16)
        
        # 2. Store in session
        request.session['mal_code_verifier'] = verifier
        request.session['mal_oauth_state'] = state

        # Store 'next' URL if present
        if 'next' in request.GET:
            request.session['mal_next_url'] = request.GET['next']
        
        # 3. Generate Auth URL using 'plain' challenge (challenge == verifier)
        challenge = verifier
        redirect_uri = request.build_absolute_uri(reverse('cal:mal_callback'))
        auth_url = MalService.get_auth_url(challenge, state=state, redirect_uri=redirect_uri)
        
        logger.info(f"Redirecting to MAL Auth: {auth_url}")
        return redirect(auth_url)

class MALCallbackView(View):
    """
    Handles the OAuth2 callback from MyAnimeList.
    Exchanges the authorization code for an access token and retrieves user profile information.
    """
    def get(self, request):
        code = request.GET.get('code')
        state = request.GET.get('state')
        
        session_verifier = request.session.get('mal_code_verifier')
        session_state = request.session.get('mal_oauth_state')
        next_url = request.session.get('mal_next_url')
        
        # Validate State & Data
        if not code or state != session_state:
            error_msg = f"OAuth callback mismatch. Code present: {bool(code)}, State matches: {state == session_state}"
            logger.error(error_msg)
            logger.error(f"Received State: {state} vs Session State: {session_state}")
            messages.error(request, StringService.get_string('msg_access_denied'))
            return redirect('cal:weekly_calendar')
            
        if not session_verifier:
            logger.error("Missing code_verifier in session")
            messages.error(request, StringService.get_string('msg_login_required'))
            return redirect('cal:weekly_calendar')
            
        try:
            # 1. Exchange code for token
            redirect_uri = request.build_absolute_uri(reverse('cal:mal_callback'))
            token_data = MalService.get_token(code, session_verifier, redirect_uri=redirect_uri)
            access_token = token_data.get('access_token')
            
            # 2. Get User Info
            user_info = MalService.get_user_info(access_token)
            username = user_info.get('name')
            
            # 3. Clean up session and redirect
            if 'mal_code_verifier' in request.session: del request.session['mal_code_verifier']
            if 'mal_oauth_state' in request.session: del request.session['mal_oauth_state']
            if 'mal_next_url' in request.session: del request.session['mal_next_url']
            
            if username:
                request.session['mal_username'] = username
                messages.success(request, f"{StringService.get_string('msg_login_success')}{username}{StringService.get_string('msg_hi_suffix')}")
                
                # Redirect to stored next_url if it exists, transforming generic URLs to user-specific ones
                if next_url:
                    # Check if next_url is one of the generic views and redirect to the user version instead
                    if next_url.endswith(reverse('cal:weekly_schedule')):
                        return redirect('cal:user_schedule', username=username)
                    elif next_url.endswith(reverse('cal:weekly_calendar')):
                        return redirect('cal:user_calendar', username=username)
                    elif next_url.endswith(reverse('cal:horizontal_calendar')):
                        return redirect('cal:horizontal_user_calendar', username=username)
                    
                    return redirect(next_url)
                return redirect('cal:user_calendar', username=username)
            
        except requests.RequestException as e:
            msg = e.response.text if e.response else str(e)
            logger.error(f"MAL Token Exchange Error: {msg}")
            messages.error(request, f"{StringService.get_string('err_login_failed_token')}{msg}")
        except Exception as e:
            logger.error(f"OAuth Callback Error: {e}")
            messages.error(request, f"{StringService.get_string('err_login_failed_unexpected')}{e}")
            
        return redirect('cal:weekly_calendar')

class MALLogoutView(View):
    """
    Logs the user out of the application by clearing MAL-specific session data.
    """
    def get(self, request):
        next_url = request.GET.get('next')

        # Clear specific session keys
        keys_to_clear = ['mal_code_verifier', 'mal_oauth_state', 'mal_username']
        for key in keys_to_clear:
            if key in request.session:
                del request.session[key]
        
        messages.success(request, StringService.get_string('msg_logout_success'))
        
        if next_url:
            return redirect(next_url)
        return redirect('cal:weekly_calendar')


class BaseAnimeView(generic.TemplateView):
    """
    Base view for Anime Calendar pages. Handles authentication checks,
    context setup, and data fetching from the MalService.
    """
    def get_title(self, context):
        """
        Returns the dynamic title for the page based on the context.
        """
        return StringService.get_string('title_fallback')

    def get(self, request, *args, **kwargs):
        # Access Control Check
        target_username = self.kwargs.get('username') or request.GET.get('username')
        view_mode = request.GET.get('view')
        
        # If explicitly asking for seasonal view, bypass username checks
        if view_mode == 'seasonal':
             return super().get(request, *args, **kwargs)

        if target_username:
            session_username = request.session.get('mal_username')
            if not session_username:
                messages.error(request, StringService.get_string('msg_login_required'))
                return redirect('cal:mal_login')
            if session_username != target_username:
                messages.error(request, StringService.get_string('msg_access_denied'))
                return redirect('cal:user_calendar', username=session_username)
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        """
        Populates the template context with anime schedule data and UI flags.
        Distinguishes between user-specific and seasonal views.
        """
        context = super().get_context_data(**kwargs)
        
        # Check login status for UI
        context['user_is_authenticated'] = bool(self.request.session.get('mal_username'))
        context['current_username'] = self.request.session.get('mal_username')
        
        username = self.kwargs.get('username') or self.request.GET.get('username')
        view_mode = self.request.GET.get('view')

        # Default to logged-in user if available and no specific user requested AND not in seasonal mode
        if not username and context['user_is_authenticated'] and view_mode != 'seasonal':
            username = context['current_username']

        is_seasonal = (view_mode == 'seasonal')
        context['is_seasonal'] = is_seasonal

        if username and not is_seasonal:
            status = self.request.GET.get('status', 'watching')
            schedule, max_cols = MalService.get_user_anime_list(username, status=status)
            
            # Check for empty schedule
            if not any(schedule.values()):
                context['no_shows'] = True

            context['current_status'] = status
            
            # Set season for background
            c_season = MalService.get_current_season()
            context['current_season'] = c_season
            add_filter_flags_to_context(context, status=status, season=c_season)
        else:
            year = int(self.request.GET.get('year', datetime.now().year))
            season = self.request.GET.get('season', MalService.get_current_season())
            schedule, max_cols = MalService.get_seasonal_schedule(year=str(year), season=season)
            
            context['current_year'] = year
            context['current_season'] = season
            add_filter_flags_to_context(context, season=season)

        context['schedule'] = schedule
        # max_cols might not be used by all views (e.g. Schedule), but it's returned by service
        self.max_cols = max_cols 
        
        # Set the title dynamically
        context['page_title'] = self.get_title(context)
        
        return context


class BaseCalendarView(BaseAnimeView):
    """
    Base view for calendar-style layouts (Weekly and Horizontal columns).
    Adds grid-specific data like hours and days to the context.
    """
    def get_context_data(self, **kwargs):
        """
        Adds calendar-specific grid data (hours, days, max_cols) to the context.
        """
        context = super().get_context_data(**kwargs)
        
        # Prepare a grid structure: Hours 0-23
        hours = range(24)
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        context['max_cols'] = self.max_cols
        context['days'] = days
        context['hours'] = [f"{h:02d}:00" for h in hours]
        
        return context


class WeeklySchedule(BaseAnimeView):
    """
    Renders a vertical list-based weekly schedule.
    """
    template_name = 'cal/weekly_schedule.html'

    def get_title(self, context):
        if context.get('is_seasonal'):
            return StringService.get_string('nav_app_title_default')
        # Since 'schedule' key updates are handled in base, we just return the title string
        # usage in template might expect 'schedule_title' key specifically?
        # Let's align template variable if needed or set it here.
        # Looking at original code: context['schedule_title']
        username = context.get('current_username')
        # Wait, strictly speaking, if we are in user mode but viewing another user (if allowed in future),
        # we might want that username. But logically 'username' var in base method is local.
        # We can reconstruct it or trust context.
        # Actually context doesn't explicitly store the target username in a specific clean key for title usage
        # other than implied.
        target_user = self.request.GET.get('username') or context.get('current_username')
        return f"{StringService.get_string('title_user_schedule_prefix')}{target_user}"

    def get_context_data(self, **kwargs):
        """
        Sets the title for the weekly schedule view.
        """
        context = super().get_context_data(**kwargs)
        # Map generic title to specific key expected by template if they differ
        # Original used 'schedule_title'
        if context['is_seasonal']:
             context['schedule_title'] = StringService.get_string('nav_app_title_default')
        else:
             # Re-derive username if needed or grab from request like before
             # To be safe and identical to before:
             cutoff_user = self.kwargs.get('username') or self.request.GET.get('username') or context.get('current_username')
             context['schedule_title'] = f"{StringService.get_string('title_user_schedule_prefix')}{cutoff_user}"

        return context


class LoadingView(generic.TemplateView):
    # Just a placeholder if there was one, effectively WeeklySchedule was the first View
    pass


class LandingPageView(generic.TemplateView):
    """
    Renders the landing page of the application.
    """
    template_name = 'cal/landing.html'

    def get_context_data(self, **kwargs):
        """
        Prepares context for the landing page, including auth status and current season.
        """
        context = super().get_context_data(**kwargs)
        context['user_is_authenticated'] = bool(self.request.session.get('mal_username'))
        context['current_username'] = self.request.session.get('mal_username')
        context['current_season'] = MalService.get_current_season()
        return context


class WeeklyCalendar(BaseCalendarView):
    """
    Renders a grid-based weekly calendar view.
    """
    template_name = 'cal/weekly_calendar.html'

    def get_context_data(self, **kwargs):
        """
        Sets the title for the weekly calendar view.
        """
        context = super().get_context_data(**kwargs)
        if context['is_seasonal']:
            context['calendar_title'] = StringService.get_string('nav_seasonal_calendar')
        else:
            cutoff_user = self.kwargs.get('username') or self.request.GET.get('username') or context.get('current_username')
            context['calendar_title'] = f"{StringService.get_string('title_user_calendar_prefix')}{cutoff_user}"
        return context


class HorizontalCalendar(BaseCalendarView):
    """
    Renders a horizontal scrolling calendar view.
    """
    template_name = 'cal/horizontal_calendar.html'

    def get_context_data(self, **kwargs):
        """
        Sets the title for the horizontal calendar view.
        """
        context = super().get_context_data(**kwargs)
        if context['is_seasonal']:
            context['calendar_title'] = StringService.get_string('title_nav_horizontal_calendar')
        else:
            cutoff_user = self.kwargs.get('username') or self.request.GET.get('username') or context.get('current_username')
            context['calendar_title'] = f"{StringService.get_string('title_user_horizontal_prefix')}{cutoff_user}"
        return context
