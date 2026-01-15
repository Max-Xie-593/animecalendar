"""
URL configuration for the AnimeCalendar 'cal' app.
Defines paths for schedules, calendars, authentication, and landing pages.
"""
from django.urls import path
from . import views

app_name = 'cal'
urlpatterns = [
    path('schedule/', views.WeeklySchedule.as_view(), name='weekly_schedule'),
    path('schedule/user/<str:username>/', views.WeeklySchedule.as_view(), name='user_schedule'),
    path('vertical/', views.WeeklyCalendar.as_view(), name='weekly_calendar'),
    path('horizontal/', views.HorizontalCalendar.as_view(), name='horizontal_calendar'),
    path('vertical/user/<str:username>/', views.WeeklyCalendar.as_view(), name='user_calendar'),
    path('horizontal/user/<str:username>/', views.HorizontalCalendar.as_view(), name='horizontal_user_calendar'),
    path('login/', views.MALLoginView.as_view(), name='mal_login'),
    path('logout/', views.MALLogoutView.as_view(), name='mal_logout'),
    path('oauth/callback/', views.MALCallbackView.as_view(), name='mal_callback'),
    path('landing/', views.LandingPageView.as_view(), name='landing_page'),
]