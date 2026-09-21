import React from 'react';
import { ScheduleMap } from '../../types/anime';
import { AnimeCard } from '../cards/AnimeCard';
import { Calendar } from 'lucide-react';

export interface WeeklyScheduleProps {
  schedule: ScheduleMap;
}

const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

export const WeeklySchedule: React.FC<WeeklyScheduleProps> = ({ schedule }) => {
  return (
    <div className="space-y-8 w-full max-w-5xl mx-auto">
      {DAYS.map((day) => {
        const dayShows = schedule[day] || [];

        return (
          <section
            key={day}
            className="rounded-2xl glass-panel p-5 sm:p-6 border border-white/10 shadow-xl space-y-4"
          >
            <div className="flex items-center justify-between border-b border-white/10 pb-3">
              <div className="flex items-center gap-2.5">
                <Calendar className="text-purple-400" size={20} />
                <h2 className="text-xl font-bold tracking-wide text-white">{day}</h2>
              </div>
              <span className="text-xs font-mono text-white/50 bg-white/5 px-2.5 py-1 rounded-full border border-white/10">
                {dayShows.length} {dayShows.length === 1 ? 'show' : 'shows'}
              </span>
            </div>

            {dayShows.length === 0 ? (
              <div className="py-8 text-center text-white/40 text-sm italic">
                No anime scheduled for {day}
              </div>
            ) : (
              <div className="grid grid-cols-1 gap-3">
                {dayShows.map((show, idx) => (
                  <AnimeCard key={`${show.title}-${idx}`} show={show} compact={false} />
                ))}
              </div>
            )}
          </section>
        );
      })}
    </div>
  );
};
