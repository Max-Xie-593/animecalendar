import React, { useState, useEffect, useRef } from 'react';
import {
  fetchSeasonalSchedule,
  fetchUserSchedule,
  getAuthLoginUrl,
  exchangeAuthToken,
  fetchUserProfile,
} from './services/api';
import {
  ScheduleMap,
  SeasonType,
  ViewMode,
  UserProfile,
  WatchlistStatus,
} from './types/anime';
import { SeasonalBackground } from './components/layout/SeasonalBackground';
import { Header } from './components/layout/Header';
import { WeeklyCalendar } from './components/calendar/WeeklyCalendar';
import { WeeklySchedule } from './components/calendar/WeeklySchedule';
import { HorizontalTimeline } from './components/calendar/HorizontalTimeline';
import { ExportImageModal } from './components/common/ExportImageModal';
import { Loader2, AlertCircle } from 'lucide-react';

import { getCurrentSeasonAndYear } from './utils/season';

export const App: React.FC = () => {
  // Detect browser local timezone
  const defaultTz = Intl.DateTimeFormat().resolvedOptions().timeZone || 'America/Chicago';
  const initial = getCurrentSeasonAndYear();

  const [season, setSeason] = useState<SeasonType>(initial.season);
  const [year, setYear] = useState<number>(initial.year);
  const [timezone, setTimezone] = useState<string>(defaultTz);
  const [viewMode, setViewMode] = useState<ViewMode>('calendar');
  const [watchlistStatus, setWatchlistStatus] = useState<WatchlistStatus>('watching');

  const [user, setUser] = useState<UserProfile | null>(null);
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('mal_token'));

  const [schedule, setSchedule] = useState<ScheduleMap>({
    Monday: [],
    Tuesday: [],
    Wednesday: [],
    Thursday: [],
    Friday: [],
    Saturday: [],
    Sunday: [],
  });
  const [dailyMaxCols, setDailyMaxCols] = useState<Record<string, number>>({});
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [isExportOpen, setIsExportOpen] = useState<boolean>(false);

  const scheduleCaptureRef = useRef<HTMLDivElement>(null);

  // Handle MAL OAuth callback if present in URL
  useEffect(() => {
    const urlParams = new URLSearchParams(window.location.search);
    const code = urlParams.get('code');
    const storedVerifier = localStorage.getItem('mal_code_verifier');

    if (code && storedVerifier) {
      const redirectUri = `${window.location.origin}/`;
      setLoading(true);

      exchangeAuthToken(code, storedVerifier, redirectUri)
        .then((data) => {
          localStorage.setItem('mal_token', data.access_token);
          setToken(data.access_token);
          localStorage.removeItem('mal_code_verifier');
          // Clean URL
          window.history.replaceState({}, document.title, window.location.pathname);
        })
        .catch((err) => {
          console.error('OAuth Callback Failed:', err);
          setError('Failed to complete MyAnimeList login.');
        })
        .finally(() => setLoading(false));
    }
  }, []);

  // Fetch User profile when token exists
  useEffect(() => {
    if (token) {
      fetchUserProfile(token)
        .then(setUser)
        .catch((err) => {
          console.error('Invalid token or user fetch failed:', err);
          handleLogout();
        });
    }
  }, [token]);

  // Load schedule data (Personal or Seasonal)
  useEffect(() => {
    let isActive = true;
    setLoading(true);
    setError(null);

    const load = async () => {
      try {
        if (user && token) {
          const data = await fetchUserSchedule(user.name, watchlistStatus, token, timezone);
          if (isActive) {
            setSchedule(data.schedule);
            setDailyMaxCols(data.daily_max_cols || {});
          }
        } else {
          const data = await fetchSeasonalSchedule(year, season, timezone);
          if (isActive) {
            setSchedule(data.schedule);
            setDailyMaxCols(data.daily_max_cols || {});
          }
        }
      } catch (err: any) {
        if (isActive) {
          console.error('Failed to load schedule:', err);
          setError(err?.message || 'Unable to load anime schedule. Please check backend connection.');
        }
      } finally {
        if (isActive) {
          setLoading(false);
        }
      }
    };

    load();

    return () => {
      isActive = false;
    };
  }, [user, token, watchlistStatus, year, season, timezone]);

  // Auth Handlers
  const handleLogin = async () => {
    try {
      const redirectUri = `${window.location.origin}/`;
      const { auth_url, code_verifier } = await getAuthLoginUrl(redirectUri);
      localStorage.setItem('mal_code_verifier', code_verifier);
      window.location.href = auth_url;
    } catch (err) {
      console.error('Failed to initiate login:', err);
      setError('Could not connect to MAL OAuth service.');
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('mal_token');
    localStorage.removeItem('mal_code_verifier');
    setToken(null);
    setUser(null);
  };

  return (
    <div className="min-h-screen relative flex flex-col selection:bg-purple-500/30 selection:text-purple-200">
      {/* Dynamic Seasonal Background */}
      <SeasonalBackground season={season} />

      {/* Glassmorphic Navigation Header */}
      <Header
        currentSeason={season}
        currentYear={year}
        onSeasonChange={(s, y) => {
          setSeason(s);
          setYear(y);
        }}
        viewMode={viewMode}
        onViewModeChange={setViewMode}
        timezone={timezone}
        onTimezoneChange={setTimezone}
        user={user}
        onLoginClick={handleLogin}
        onLogoutClick={handleLogout}
        watchlistStatus={watchlistStatus}
        onWatchlistStatusChange={setWatchlistStatus}
        onExportClick={() => setIsExportOpen(true)}
      />

      {/* Main Content Dashboard */}
      <main className="flex-1 w-full px-2 sm:px-4 lg:px-6 pb-16">
        {error && (
          <div className="mb-6 p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 flex items-center gap-3 text-rose-300 text-sm">
            <AlertCircle size={18} className="flex-shrink-0" />
            <span className="flex-1">{error}</span>
            <button
              onClick={() => setError(null)}
              className="px-2.5 py-1 rounded bg-rose-500/20 hover:bg-rose-500/30 text-xs font-semibold text-white"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* Schedule View Container */}
        <div ref={scheduleCaptureRef}>
          {loading ? (
            <div className="h-[600px] flex flex-col items-center justify-center gap-3 glass-panel rounded-2xl border border-white/10">
              <Loader2 className="animate-spin text-purple-400" size={36} />
              <p className="text-sm font-medium text-white/60">
                Loading {season.toUpperCase()} {year} schedule...
              </p>
            </div>
          ) : (
            <>
              {viewMode === 'calendar' && (
                <WeeklyCalendar schedule={schedule} dailyMaxCols={dailyMaxCols} />
              )}
              {viewMode === 'schedule' && <WeeklySchedule schedule={schedule} />}
              {viewMode === 'timeline' && (
                <HorizontalTimeline schedule={schedule} dailyMaxCols={dailyMaxCols} />
              )}
            </>
          )}
        </div>
      </main>

      {/* High-Resolution PNG Export Modal */}
      <ExportImageModal
        isOpen={isExportOpen}
        onClose={() => setIsExportOpen(false)}
        targetRef={scheduleCaptureRef}
        season={season}
        year={year}
      />

      {/* Footer */}
      <footer className="w-full border-t border-white/10 py-6 text-center text-xs text-white/40 glass-panel mt-auto">
        <p>
          AnimeCalendar v2.0 • Powered by{' '}
          <a
            href="https://myanimelist.net"
            target="_blank"
            rel="noopener noreferrer"
            className="text-purple-400 hover:underline"
          >
            MyAnimeList API
          </a>{' '}
          • FastAPI & React
        </p>
      </footer>
    </div>
  );
};

export default App;
