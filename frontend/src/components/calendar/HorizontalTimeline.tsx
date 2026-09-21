import React, { useState, useEffect } from 'react';
import { ScheduleMap } from '../../types/anime';
import { AnimeCard } from '../cards/AnimeCard';

export interface HorizontalTimelineProps {
  schedule: ScheduleMap;
  dailyMaxCols?: Record<string, number>;
}

const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
const HOURS = Array.from({ length: 24 }, (_, i) => i);

// Layout scaling constants matching the original Django horizontal calendar
// 2.5px per minute = 150px per hour => 30m show is 75px wide (or 105px for standard poster aspect)
const PIXELS_PER_MINUTE = 2.5; // 150px per hour
const HALF_HOUR_WIDTH = 75; // 75px
const HOUR_WIDTH = 150; // 150px
const TOTAL_WIDTH = 1440 * PIXELS_PER_MINUTE; // 3600px
const ROW_HEIGHT = 105; // 105px height per track row from Django style.scss

export const HorizontalTimeline: React.FC<HorizontalTimelineProps> = ({
  schedule,
  dailyMaxCols = {},
}) => {
  const [currentTimeMinutes, setCurrentTimeMinutes] = useState<number | null>(null);
  const [currentDayIndex, setCurrentDayIndex] = useState<number | null>(null);

  // Update current time indicator every minute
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
  return (
    <div className="w-full overflow-x-auto pb-6">
      <div className="w-fit mx-auto rounded-2xl glass-panel border border-white/10 shadow-2xl overflow-hidden">
        {/* Horizontal Time Header (X-Axis) */}
        <div className="flex border-b border-white/10 sticky top-0 z-20 bg-[#161622]/95 backdrop-blur-md">
          {/* Top-left corner day label placeholder */}
          <div className="w-[100px] flex-shrink-0 py-3 px-3 text-center text-xs font-mono font-bold text-white/40 border-r border-white/10 sticky left-0 z-30 bg-[#161622]/95">
            DAY
          </div>

          {/* 24 Hour Time Markers running horizontally across 3600px */}
          <div className="flex relative select-none bg-[#13131c]/60" style={{ width: `${TOTAL_WIDTH}px` }}>
            {HOURS.map((hour) => (
              <div
                key={hour}
                style={{ width: `${HOUR_WIDTH}px` }}
                className="flex-shrink-0 text-[11px] font-mono text-white/40 pl-2 pt-2.5 border-r border-white/10"
              >
                {`${hour.toString().padStart(2, '0')}:00`}
              </div>
            ))}

            {/* Current Time Header Pip */}
            {currentTimeMinutes !== null && (
              <div
                style={{ left: `${currentTimeMinutes * PIXELS_PER_MINUTE}px` }}
                className="absolute top-0 bottom-0 pointer-events-none flex flex-col items-center -ml-[4px] z-10"
              >
                <div className="w-2 h-2 rounded-full bg-cyan-400 shadow-[0_0_8px_#22d3ee] mt-1" />
                <div className="w-[1px] h-full bg-cyan-400/40" />
              </div>
            )}
          </div>
        </div>

        {/* Horizontal Calendar Body: 7 Day Rows */}
        <div className="divide-y divide-white/10">
          {DAYS.map((day, dayIdx) => {
            const dayShows = schedule[day] || [];
            const dayRows = Math.max(dailyMaxCols[day] || 1, 1);
            const rowHeight = Math.max(dayRows * ROW_HEIGHT, ROW_HEIGHT);
            const isToday = dayIdx === currentDayIndex;

            return (
              <div
                key={day}
                style={{ height: `${rowHeight}px` }}
                className={`flex relative ${isToday ? 'bg-cyan-500/[0.03]' : ''}`}
              >
                {/* Sticky Day Label (Left Y-Axis) */}
                <div
                  className={`w-[100px] flex-shrink-0 p-3 border-r border-white/10 sticky left-0 z-20 backdrop-blur-md flex flex-col justify-center text-center ${
                    isToday ? 'bg-[#181a28]/95 border-r-cyan-500/30' : 'bg-[#161622]/95'
                  }`}
                >
                  <span
                    className={`font-bold text-xs uppercase tracking-wider block truncate ${
                      isToday ? 'text-cyan-400 font-extrabold' : 'text-purple-200'
                    }`}
                  >
                    {day}
                  </span>
                  {isToday && (
                    <span className="inline-block my-0.5 px-1.5 py-0.5 rounded text-[9px] font-bold bg-cyan-500/20 text-cyan-300 border border-cyan-500/30 mx-auto">
                      TODAY
                    </span>
                  )}
                  <span className="text-[11px] text-white/40 font-mono">
                    {dayShows.length} {dayShows.length === 1 ? 'show' : 'shows'}
                  </span>
                </div>

                {/* Horizontal Time Grid Track with hour & half-hour vertical guidelines */}
                <div
                  className="relative flex-shrink-0 h-full"
                  style={{ width: `${TOTAL_WIDTH}px` }}
                >
                  {/* Current Time Indicator Line for Today */}
                  {isToday && currentTimeMinutes !== null && (
                    <div
                      style={{ left: `${currentTimeMinutes * PIXELS_PER_MINUTE}px` }}
                      className="absolute top-0 bottom-0 z-20 pointer-events-none flex flex-col items-center -ml-[5px]"
                    >
                      <div className="w-2.5 h-2.5 rounded-full bg-cyan-400 shadow-[0_0_10px_#22d3ee] -mt-1" />
                      <div className="w-[2px] h-full bg-gradient-to-b from-cyan-400 via-purple-400 to-transparent shadow-[0_0_8px_#22d3ee]" />
                    </div>
                  )}

                  {/* Vertical Guidelines: solid on the hour, dashed on half-hour */}
                  <div className="absolute inset-0 flex pointer-events-none">
                    {HOURS.map((hour) => (
                      <div
                        key={hour}
                        style={{ width: `${HOUR_WIDTH}px` }}
                        className="flex-shrink-0 h-full border-r border-white/10 relative"
                      >
                        {/* 30-min dashed line */}
                        <div
                          style={{ left: `${HALF_HOUR_WIDTH}px` }}
                          className="absolute inset-y-0 border-r border-white/5 border-dashed"
                        />
                      </div>
                    ))}
                  </div>

                  {/* Render Anime Cards along the horizontal timeline */}
                  {dayShows.map((show, sIdx) => {
                    const leftMinutes = show.top ?? 0;
                    const leftPx = leftMinutes * PIXELS_PER_MINUTE;
                    const durationMinutes = Math.max(show.duration || 30, 20);
                    // Match Django horizontal card dimensions: width = duration * 2.5px, height = 105px
                    const cardWidth = Math.max(durationMinutes * PIXELS_PER_MINUTE, 75);

                    const colIdx = show.col_idx ?? 0;
                    const topPx = colIdx * ROW_HEIGHT;

                    // For the topmost row (Monday / col_idx 0), flip tooltip to bottom so it never clashes with the site header
                    const isTopmost = dayIdx === 0 && colIdx === 0;

                    return (
                      <div
                        key={`${show.title}-${sIdx}`}
                        style={{
                          left: `${leftPx}px`,
                          width: `${cardWidth}px`,
                          top: `${topPx}px`,
                          height: `${ROW_HEIGHT}px`,
                          padding: '2px',
                        }}
                        className="absolute z-10 hover:z-30"
                      >
                        <AnimeCard
                          show={show}
                          compact={true}
                          tooltipPlacement={isTopmost ? 'bottom' : 'top'}
                        />
                      </div>
                    );
                  })}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
