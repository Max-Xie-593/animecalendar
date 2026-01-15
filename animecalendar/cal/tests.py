from django.test import TestCase, RequestFactory, Client
from django.urls import reverse
from django.contrib.sessions.middleware import SessionMiddleware
from unittest.mock import patch, MagicMock
from datetime import datetime
from .services import MalService
from .views import MALLoginView, WeeklySchedule, WeeklyCalendar, HorizontalCalendar, BaseAnimeView

class TestMalService(TestCase):
    """
    Unit tests for the MalService class and related utility functions, 
    focusing on data processing and API interaction logic.
    """
    def setUp(self):
        """
        Sets up sample anime data for use in layout clustering tests.
        """
        self.sample_shows = [
            {'title': 'Show A', 'day': 'Monday', 'time': '10:00', 'duration': 30},
            {'title': 'Show B', 'day': 'Monday', 'time': '10:15', 'duration': 30}, # Overlaps A
            {'title': 'Show C', 'day': 'Tuesday', 'time': '12:00', 'duration': 60},
        ]

    def test_layout_schedule_clustering(self):
        """Test that overlapping shows are clustered and columns assigned."""
        from .services import layout_schedule
        
        schedule, daily_max_cols = layout_schedule(self.sample_shows)
        
        # Check Monday clustering
        monday_shows = schedule['Monday']
        self.assertEqual(len(monday_shows), 2)
        
        # Show A and B overlap, so they should be in the same cluster and have different columns
        # Sort by processed column to verify
        monday_shows.sort(key=lambda x: x['col'])
        self.assertEqual(monday_shows[0]['title'], 'Show A')
        self.assertEqual(monday_shows[1]['title'], 'Show B')
        
        # Width should be 50% for each if they share a cluster 
        self.assertEqual(monday_shows[0]['width'], 50.0)
        self.assertEqual(monday_shows[1]['width'], 50.0)
        
        self.assertEqual(daily_max_cols['Monday'], 2)
        self.assertEqual(daily_max_cols['Tuesday'], 1)

    def test_convert_jst_to_local(self):
        """Test JST to Local System Time conversion."""
        # Since local time depends on the system, we can't easily assert exact times without mocking system timezone
        # But we can verify it returns valid day/time format and handles logic
        
        # Or, we can mock the timezone used in the function if we could patch astimezone?
        # Simpler: just check it returns strings in the set
        d, t = MalService.convert_jst_to_local('Monday', '20:00')
        self.assertIn(d, ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'])
        self.assertRegex(t, r'\d{2}:\d{2}')

    @patch('cal.services.MalService.convert_jst_to_local')
    @patch('cal.services.MalService.get_client_id')
    @patch('requests.get')
    def test_get_seasonal_schedule(self, mock_get, mock_client_id, mock_convert):
        """
        Ensures that the seasonal schedule is correctly fetched and processed
        from the mocked MAL API response.
        """
        mock_client_id.return_value = 'test_id'
        # Mock conversion to return valid Monday time
        mock_convert.return_value = ('Monday', '10:00')
        
        mock_response = {
            'data': [
                {
                    'node': {
                        'title': 'Test Anime',
                        'broadcast': {'day_of_the_week': 'monday', 'start_time': '10:00'},
                        'average_episode_duration': 1440, # 24 mins
                        'status': 'currently_airing',
                        'mean': 7.5
                    }
                }
            ]
        }
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = mock_response
        
        schedule, max_cols = MalService.get_seasonal_schedule(2025, 'winter')
        
        self.assertTrue('Monday' in schedule)
        shows = schedule['Monday']
        self.assertEqual(len(shows), 1)
        self.assertEqual(shows[0]['title'], 'Test Anime')
        # Check rating color
        self.assertEqual(shows[0]['color_class'], 'rating-yellow') # 6.0 <= 7.5 < 8.0

    @patch('cal.services.os.environ.get')
    def test_get_client_id_secret(self, mock_env):
        """Checks if client credentials are correctly loaded from environment variables."""
        mock_env.side_effect = lambda k, d=None: 'env_val' if k in ['MAL_CLIENT_ID', 'MAL_CLIENT_SECRET'] else d
        self.assertEqual(MalService.get_client_id(), 'env_val')
        self.assertEqual(MalService.get_client_secret(), 'env_val')

    def test_get_current_season(self):
        """Validates the month-to-season mapping logic."""
        with patch('cal.services.datetime') as mock_date:
            mock_date.now.return_value.month = 1 # Jan
            self.assertEqual(MalService.get_current_season(), 'winter')
            
            mock_date.now.return_value.month = 4 # Apr
            self.assertEqual(MalService.get_current_season(), 'spring')
            
            mock_date.now.return_value.month = 7 # Jul
            self.assertEqual(MalService.get_current_season(), 'summer')
            
            mock_date.now.return_value.month = 10 # Oct
            self.assertEqual(MalService.get_current_season(), 'fall')

class TestViews(TestCase):
    """
    Integration tests for the application's views, including authentication flows,
    access control, and template rendering.
    """
    def setUp(self):
        """
        Sets up the test client and request factory.
        """
        self.client = Client()
        self.factory = RequestFactory()

    def test_mal_login_redirect(self):
        """Verifies that the login view initiates the OAuth2 redirect and sets session data."""
        response = self.client.get(reverse('cal:mal_login'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('myanimelist.net/v1/oauth2/authorize', response.url)
        
        # Verify session
        session = self.client.session
        self.assertTrue('mal_code_verifier' in session)
        self.assertTrue('mal_oauth_state' in session)

    @patch('cal.services.MalService.get_token')
    @patch('cal.services.MalService.get_user_info')
    def test_mal_callback_success(self, mock_user_info, mock_get_token):
        """Tests successful completion of the OAuth2 callback flow."""
        # Setup session first
        session = self.client.session
        session['mal_code_verifier'] = 'test_verifier'
        session['mal_oauth_state'] = 'test_state'
        session.save()
        
        # Mock returns
        mock_get_token.return_value = {'access_token': 'fake_token'}
        mock_user_info.return_value = {'name': 'TestUser'}
        
        url = reverse('cal:mal_callback') + '?code=fake_code&state=test_state'
        response = self.client.get(url)
        
        # Should redirect to user calendar
        self.assertRedirects(response, reverse('cal:user_calendar', args=['TestUser']))
        
        # Verify login in session
        self.assertEqual(self.client.session['mal_username'], 'TestUser')

    def test_weekly_schedule_view(self):
        """Ensures the seasonal weekly schedule view renders correctly for guests."""
        # Test anonymous access to seasonal schedule
        response = self.client.get(reverse('cal:weekly_schedule') + '?view=seasonal')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'cal/weekly_schedule.html')
        self.assertIn('schedule', response.context)
        self.assertTrue(response.context['is_seasonal'])

    def test_weekly_calendar_view(self):
        """Ensures the seasonal weekly calendar view renders correctly for guests."""
        # Test anonymous access to seasonal calendar
        response = self.client.get(reverse('cal:weekly_calendar') + '?view=seasonal')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'cal/weekly_calendar.html')
        self.assertIn('max_cols', response.context)
        self.assertIn('days', response.context)
        self.assertIn('hours', response.context)

    def test_access_control(self):
        """Validates that unauthorized access to private user pages is blocked."""
        # Try to access a user page without login
        # Expect redirect to login page (which then redirects to MAL)
        response = self.client.get(reverse('cal:user_calendar', args=['SomeUser']))
        
        # Check first redirect to login page
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse('cal:mal_login')))

    def test_logout(self):
        """Verifies user logout and session cleanup."""
        # Login first
        session = self.client.session
        session['mal_username'] = 'TestUser'
        session.save()
        
        response = self.client.get(reverse('cal:mal_logout'))
        self.assertRedirects(response, reverse('cal:weekly_calendar'))
        self.assertFalse('mal_username' in self.client.session)

class TestTemplateTags(TestCase):
    """
    Unit tests for custom Django template tags and filters.
    """
    def test_get_item(self):
        """Tests the `get_item` filter for dictionary access in templates."""
        from cal.templatetags.cal_extras import get_item
        d = {'a': 1, 'b': 2}
        self.assertEqual(get_item(d, 'a'), 1)
        self.assertEqual(get_item(d, 'c'), None)

    def test_year_range(self):
        """Tests the `year_range` generator for dropdown menus."""
        from cal.templatetags.cal_extras import year_range
        r = list(year_range(2026, 2024))
        self.assertEqual(r, [2026, 2025, 2024])

