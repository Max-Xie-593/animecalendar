import React, { useEffect, useState } from 'react';
import { ScheduleMap } from '../../types/anime';
import { AnimeCard } from '../cards/AnimeCard';

export interface WeeklyCalendarProps {
  schedule: ScheduleMap;
  dailyMaxCols?: Record<string, number>;
}

const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
const HOURS = Array.from({ length: 24 }, (_, i) => i);

// Layout scaling constants matching the original Django calendar
const PIXELS_PER_MINUTE = 5; // 300px per hour => 150px for a 30m show (matching Django 7200px / 1440m)
const HOUR_HEIGHT = 60 * PIXELS_PER_MINUTE; // 300px
const TOTAL_HEIGHT = 1440 * PIXELS_PER_MINUTE; // 7200px
const COL_WIDTH = 105; // Exact 105px per column slot from Django style.scss

export const WeeklyCalendar: React.FC<WeeklyCalendarProps> = ({
  schedule,
  dailyMaxCols = {},
}) => {
  const [currentTimeMinutes, setCurrentTimeMinutes] = useState<number | null>(null);
  const [currentDayIndex, setCurrentDayIndex] = useState<number | null>(null);

  // Update current time indicator
  useEffect(() => {
    const updateTime = () => {
      const now = new Date();
      // JS getDay(): 0 = Sunday, 1 = Monday ... 6 = Saturday
      const dayIdx = (now.getDay() + 6) % 7; // Monday = 0, Sunday = 6
      setCurrentDayIndex(dayIdx);
      setCurrentTimeMinutes(now.getHours() * 60 + now.getMinutes());
    };

    updateTime();
    const interval = setInterval(updateTime, 60000);
    return () => clearInterval(interval);
  }, []);

  const getDayTrackWidth = (day: string) => {
    const maxCols = Math.max(dailyMaxCols[day] || 1, 1);
    return maxCols * COL_WIDTH;
  };

  return (
    <div className="w-full overflow-x-auto pb-6">
      <div className="w-fit mx-auto rounded-2xl glass-panel border border-white/10 shadow-2xl overflow-hidden">
        {/* Day Column Headers */}
        <div className="flex border-b border-white/10 sticky top-0 z-20 bg-[#161622]/95 backdrop-blur-md">
          {/* Time column header */}
          <div className="w-[60px] flex-shrink-0 py-3 px-1 text-center text-[11px] font-mono text-white/40 border-r border-white/10">
            TIME
          </div>

          {/* Day Headers sized to match exact day tracks: max_cols * 105px */}
          {DAYS.map((day, idx) => {
            const isToday = currentDayIndex === idx;
            const dayShows = schedule[day] || [];
            const dayWidth = getDayTrackWidth(day);

            return (
              <div
                key={day}
                style={{ width: `${dayWidth}px` }}
                className={`flex-shrink-0 py-3 px-2 text-center border-r border-white/10 last:border-r-0 transition-colors ${
                  isToday ? 'bg-purple-500/15 text-purple-200' : 'text-white/80'
                }`}
              >
                <span className="text-xs uppercase tracking-wider font-bold block truncate">
                  {day}
                </span>
                <span className="text-[11px] text-white/40 font-mono">
                  {dayShows.length} {dayShows.length === 1 ? 'show' : 'shows'}
                </span>
              </div>
            );
          })}
        </div>

        {/* Calendar Body: 24 Hour Rows matching Django 7200px height */}
        <div className="flex relative" style={{ height: `${TOTAL_HEIGHT}px` }}>
          {/* Time Marker Column (Left Y-Axis: 60px) */}
          <div className="w-[60px] flex-shrink-0 border-r border-white/10 select-none bg-[#13131c]/60">
            {HOURS.map((hour) => (
              <div
                key={hour}
                style={{ height: `${HOUR_HEIGHT}px` }}
                className="text-[11px] font-mono text-white/40 text-right pr-2 pt-1 border-b border-white/10"
              >
                {`${hour.toString().padStart(2, '0')}:00`}
              </div>
            ))}
          </div>

          {/* Day Tracks with exact Django sizing: width = max_cols * 105px */}
          {DAYS.map((day, dayIdx) => {
            const dayShows = schedule[day] || [];
            const isToday = currentDayIndex === dayIdx;
            const dayWidth = getDayTrackWidth(day);

            return (
              <div
                key={day}
                style={{ width: `${dayWidth}px` }}
                className={`relative flex-shrink-0 border-r border-white/10 last:border-r-0 h-full ${
                  isToday ? 'bg-purple-900/5' : ''
                }`}
              >
                {/* Horizontal hour & half-hour grid guidelines */}
                {HOURS.map((hour) => (
                  <div
                    key={hour}
                    style={{ height: `${HOUR_HEIGHT}px` }}
                    className="border-b border-white/10 pointer-events-none relative"
                  >
                    {/* 30-min dashed line (at 150px) */}
                    <div
                      style={{ top: `${HOUR_HEIGHT / 2}px` }}
                      className="absolute inset-x-0 border-b border-white/5 border-dashed"
                    />
                  </div>
                ))}

                {/* Current Time Indicator Line for Today */}
                {isToday && currentTimeMinutes !== null && (
                  <div
                    style={{ top: `${currentTimeMinutes * PIXELS_PER_MINUTE}px` }}
                    className="absolute left-0 right-0 z-20 pointer-events-none flex items-center"
                  >
                    <div className="w-2.5 h-2.5 rounded-full bg-cyan-400 shadow-[0_0_10px_#22d3ee] -ml-1" />
                    <div className="h-[2px] w-full bg-gradient-to-r from-cyan-400 via-purple-400 to-transparent shadow-[0_0_8px_#22d3ee]" />
                  </div>
                )}

                {/* Render Anime Cards with exact Django dimensions: width 105px, left = col_idx * 105px */}
                {dayShows.map((show, sIdx) => {
                  const topMinutes = show.top ?? 0;
                  const topPx = topMinutes * PIXELS_PER_MINUTE;
                  const durationMinutes = Math.max(show.duration || 30, 20);
                  const heightPx = Math.max(durationMinutes * PIXELS_PER_MINUTE, 100);

                  const colIdx = show.col_idx ?? 0;
                  const leftPx = colIdx * COL_WIDTH;

                  // If show is at the very top of the calendar (00:00 - 01:00), flip tooltip downward
                  const isTopEdge = topMinutes < 60;

                  return (
                    <div
                      key={`${show.title}-${sIdx}`}
                      style={{
                        top: `${topPx}px`,
                        height: `${heightPx}px`,
                        left: `${leftPx}px`,
                        width: `${COL_WIDTH}px`,
                        padding: '1px',
                      }}
                      className="absolute z-10 hover:z-30"
                    >
                      <AnimeCard
                        show={show}
                        compact={true}
                        tooltipPlacement={isTopEdge ? 'bottom' : 'top'}
                      />
                    </div>
                  );
                })}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
