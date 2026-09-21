import React from 'react';
import { Calendar, List, Columns, Download, LogIn, LogOut, Clock, Sparkles } from 'lucide-react';
import { SeasonType, ViewMode, UserProfile, WatchlistStatus } from '../../types/anime';
import { Button } from '../ui/Button';
import { getCurrentSeasonAndYear } from '../../utils/season';

export interface HeaderProps {
  currentSeason: SeasonType;
  currentYear: number;
  onSeasonChange: (season: SeasonType, year: number) => void;
  viewMode: ViewMode;
  onViewModeChange: (mode: ViewMode) => void;
  timezone: string;
  onTimezoneChange: (tz: string) => void;
  user: UserProfile | null;
  onLoginClick: () => void;
  onLogoutClick: () => void;
  watchlistStatus: WatchlistStatus;
  onWatchlistStatusChange: (status: WatchlistStatus) => void;
  onExportClick: () => void;
}

const COMMON_TIMEZONES = [
  'America/Chicago',
  'America/New_York',
  'America/Los_Angeles',
  'America/Denver',
  'Europe/London',
  'Europe/Paris',
  'Asia/Tokyo',
  'Australia/Sydney',
  'UTC',
];

const SEASONS: SeasonType[] = ['winter', 'spring', 'summer', 'fall'];

export const Header: React.FC<HeaderProps> = ({
  currentSeason,
  currentYear,
  onSeasonChange,
  viewMode,
  onViewModeChange,
  timezone,
  onTimezoneChange,
  user,
  onLoginClick,
  onLogoutClick,
  watchlistStatus,
  onWatchlistStatusChange,
  onExportClick,
}) => {
  const { season: liveSeason, year: liveYear } = getCurrentSeasonAndYear();
  const maxYear = Math.max(liveYear + 2, currentYear, 2027);
  const minYear = Math.min(1950, currentYear);
  const availableYears = Array.from(
    { length: maxYear - minYear + 1 },
    (_, i) => maxYear - i
  );

  return (
    <header className="sticky top-0 z-40 w-full glass-panel border-b border-white/10 mb-6 backdrop-blur-xl">
      <div className="w-full px-4 sm:px-6 lg:px-8 py-3 space-y-3">
        {/* Top Row: Logo, View Switcher, User Auth, Export */}
        <div className="flex flex-wrap items-center justify-between gap-3">
          {/* Logo */}
          <div
            className="flex items-center gap-2 cursor-pointer transition-transform active:scale-95"
            onClick={() => onSeasonChange(liveSeason, liveYear)}
            title="Reset to current season"
          >
            <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-purple-600 to-cyan-400 p-0.5 flex items-center justify-center shadow-lg shadow-purple-500/20">
              <div className="w-full h-full bg-[#121218] rounded-[10px] flex items-center justify-center">
                <Sparkles size={18} className="text-purple-300" />
              </div>
            </div>
            <div>
              <h1 className="text-lg font-black tracking-tight bg-gradient-to-r from-white via-purple-200 to-purple-400 bg-clip-text text-transparent">
                AnimeCalendar
              </h1>
            </div>
          </div>

          {/* View Mode Switcher */}
          <div className="flex items-center bg-black/40 p-1 rounded-xl border border-white/10">
            <button
              onClick={() => onViewModeChange('calendar')}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                viewMode === 'calendar'
                  ? 'bg-purple-600 text-white shadow-md'
                  : 'text-white/60 hover:text-white hover:bg-white/5'
              }`}
            >
              <Columns size={14} />
              <span className="hidden sm:inline">Weekly Calendar</span>
            </button>
            <button
              onClick={() => onViewModeChange('schedule')}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                viewMode === 'schedule'
                  ? 'bg-purple-600 text-white shadow-md'
                  : 'text-white/60 hover:text-white hover:bg-white/5'
              }`}
            >
              <List size={14} />
              <span className="hidden sm:inline">Schedule</span>
            </button>
            <button
              onClick={() => onViewModeChange('timeline')}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                viewMode === 'timeline'
                  ? 'bg-purple-600 text-white shadow-md'
                  : 'text-white/60 hover:text-white hover:bg-white/5'
              }`}
            >
              <Calendar size={14} />
              <span className="hidden sm:inline">Timeline</span>
            </button>
          </div>

          {/* Right Actions: Export & Auth */}
          <div className="flex items-center gap-2.5">
            <Button
              variant="secondary"
              size="sm"
              icon={<Download size={14} />}
              onClick={onExportClick}
              className="hidden md:inline-flex"
            >
              Export PNG
            </Button>

            {user ? (
              <div className="flex items-center gap-2 bg-white/5 pl-2 pr-1 py-1 rounded-xl border border-white/10">
                {user.picture ? (
                  <img src={user.picture} alt={user.name} className="w-6 h-6 rounded-full object-cover" />
                ) : (
                  <div className="w-6 h-6 rounded-full bg-purple-600/50 flex items-center justify-center text-[10px] font-bold">
                    {user.name.charAt(0).toUpperCase()}
                  </div>
                )}
                <span className="text-xs font-semibold text-white/90 max-w-[100px] truncate">
                  {user.name}
                </span>
                <button
                  onClick={onLogoutClick}
                  className="p-1 text-white/40 hover:text-rose-400 rounded transition-colors"
                  title="Logout"
                >
                  <LogOut size={14} />
                </button>
              </div>
            ) : (
              <Button
                variant="primary"
                size="sm"
                icon={<LogIn size={14} />}
                onClick={onLoginClick}
              >
                MAL Login
              </Button>
            )}
          </div>
        </div>

        {/* Bottom Row: Season & Year Selector, Timezone, Watchlist Filter */}
        <div className="flex flex-wrap items-center justify-between gap-3 pt-1 border-t border-white/5">
          {/* Season and Year Tabs */}
          <div className="flex items-center gap-2 flex-wrap">
            <div className="flex bg-black/40 p-0.5 rounded-lg border border-white/10">
              {SEASONS.map((s) => (
                <button
                  key={s}
                  onClick={() => onSeasonChange(s, currentYear)}
                  className={`px-2.5 py-1 rounded-md text-xs font-bold capitalize transition-all ${
                    currentSeason === s
                      ? 'bg-purple-600 text-white shadow'
                      : 'text-white/60 hover:text-white'
                  }`}
                >
                  {s}
                </button>
              ))}
            </div>

            {/* Year Selector */}
            <select
              value={currentYear}
              onChange={(e) => onSeasonChange(currentSeason, parseInt(e.target.value))}
              className="bg-black/40 border border-white/10 rounded-lg px-2 py-1 text-xs font-bold text-white focus:outline-none focus:border-purple-500 cursor-pointer"
            >
              {availableYears.map((yr) => (
                <option key={yr} value={yr} className="bg-[#1a1a24] text-white">
                  {yr}
                </option>
              ))}
            </select>
          </div>

          {/* User Watchlist Toggle (When logged in) */}
          {user && (
            <div className="flex items-center bg-black/40 p-0.5 rounded-lg border border-white/10 text-xs">
              <button
                onClick={() => onWatchlistStatusChange('watching')}
                className={`px-3 py-1 rounded-md font-semibold transition-all ${
                  watchlistStatus === 'watching'
                    ? 'bg-purple-600 text-white'
                    : 'text-white/60 hover:text-white'
                }`}
              >
                Watching
              </button>
              <button
                onClick={() => onWatchlistStatusChange('plan_to_watch')}
                className={`px-3 py-1 rounded-md font-semibold transition-all ${
                  watchlistStatus === 'plan_to_watch'
                    ? 'bg-purple-600 text-white'
                    : 'text-white/60 hover:text-white'
                }`}
              >
                Plan to Watch
              </button>
            </div>
          )}

          {/* Timezone Selector */}
          <div className="flex items-center gap-1.5 text-xs text-white/70">
            <Clock size={13} className="text-purple-400" />
            <select
              value={timezone}
              onChange={(e) => onTimezoneChange(e.target.value)}
              className="bg-black/40 border border-white/10 rounded-lg px-2 py-1 text-xs text-white/90 focus:outline-none focus:border-purple-500 cursor-pointer"
            >
              {!COMMON_TIMEZONES.includes(timezone) && (
                <option value={timezone} className="bg-[#1a1a24] text-white">
                  {timezone} (Local)
                </option>
              )}
              {COMMON_TIMEZONES.map((tz) => (
                <option key={tz} value={tz} className="bg-[#1a1a24] text-white">
                  {tz}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>
    </header>
  );
};
