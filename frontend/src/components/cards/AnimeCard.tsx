import React, { useState } from 'react';
import { ExternalLink, Clock, Info } from 'lucide-react';
import { AnimeShow } from '../../types/anime';
import { Badge } from '../ui/Badge';
import { Modal } from '../ui/Modal';

export interface AnimeCardProps {
  show: AnimeShow;
  compact?: boolean;
  tooltipPlacement?: 'top' | 'bottom';
}

export const AnimeCard: React.FC<AnimeCardProps> = ({
  show,
  compact = false,
  tooltipPlacement = 'top',
}) => {
  const [isDetailOpen, setIsDetailOpen] = useState(false);

  const getScoreBadgeColor = (): 'green' | 'yellow' | 'red' | 'blue' | 'default' => {
    if (show.rating !== null && show.rating !== undefined) {
      if (show.rating >= 8.0) return 'green';
      if (show.rating >= 6.0) return 'yellow';
      return 'red';
    }
    return 'blue';
  };

  const getBorderColor = (): string => {
    if (show.rating !== null && show.rating !== undefined) {
      if (show.rating >= 8.0) return 'border-emerald-500 hover:border-emerald-400 hover:shadow-[0_0_15px_rgba(16,185,129,0.5)]';
      if (show.rating >= 6.0) return 'border-amber-400 hover:border-amber-300 hover:shadow-[0_0_15px_rgba(251,191,36,0.5)]';
      return 'border-rose-500 hover:border-rose-400 hover:shadow-[0_0_15px_rgba(244,63,94,0.5)]';
    }
    return 'border-sky-500 hover:border-sky-400 hover:shadow-[0_0_15px_rgba(14,165,233,0.5)]';
  };

  const handleOpenDetail = (e: React.MouseEvent) => {
    e.stopPropagation();
    setIsDetailOpen(true);
  };

  // Compact card (used inside Calendar Grid cells and Timeline blocks)
  if (compact) {
    const isBottomTooltip = tooltipPlacement === 'bottom';

    return (
      <>
        <div
          onClick={handleOpenDetail}
          className={`group relative h-full w-full rounded-md cursor-pointer transition-all duration-200 hover:z-50 hover:scale-110 hover:shadow-[0_12px_32px_rgba(0,0,0,0.85)] border-2 ${getBorderColor()} bg-[#161622] overflow-visible`}
        >
          {/* Main Visual: Full Poster Art */}
          <div className="w-full h-full rounded-[4px] overflow-hidden relative">
            {show.image_url ? (
              <>
                <img
                  src={show.image_url}
                  alt={show.title}
                  className="w-full h-full object-cover object-center block transform group-hover:scale-105 transition-transform duration-300"
                  loading="lazy"
                />
                {/* Subtle dark gradient overlay at bottom for legibility of mini time badge */}
                <div className="absolute inset-x-0 bottom-0 h-6 bg-gradient-to-t from-black/80 via-black/40 to-transparent pointer-events-none" />
                <span className="absolute bottom-0.5 right-1 text-[9px] font-mono font-semibold text-white/90 drop-shadow-[0_1px_2px_rgba(0,0,0,0.9)] pointer-events-none">
                  {show.time}
                </span>
              </>
            ) : (
              /* Fallback when no image exists: sleek glass title + time block */
              <div className="w-full h-full p-2 flex flex-col justify-between overflow-hidden bg-gradient-to-b from-purple-950/40 to-[#161622]">
                <div className="text-[11px] font-bold text-white line-clamp-2 leading-tight">
                  {show.title}
                </div>
                <div className="text-[10px] font-mono text-purple-300 font-semibold">
                  {show.time}
                </div>
              </div>
            )}
          </div>

          {/* Floating Hover Tooltip with Vite Glass Visuals */}
          <div
            className={`invisible opacity-0 group-hover:visible group-hover:opacity-100 transition-all duration-200 pointer-events-none absolute left-1/2 -translate-x-1/2 w-max max-w-[260px] p-3 rounded-xl glass-panel border border-white/20 shadow-2xl z-[100] text-center backdrop-blur-xl bg-[#12121c]/95 ${
              isBottomTooltip
                ? 'top-full mt-2.5'
                : 'bottom-full mb-2.5'
            }`}
          >
            <span className="block font-bold text-xs text-white leading-snug mb-1">
              {show.title}
            </span>
            <div className="flex items-center justify-center gap-1.5 text-[11px] font-mono text-purple-200/80 mb-2">
              <Clock size={11} className="text-purple-400" />
              <span>{show.time} {show.end_time ? `- ${show.end_time}` : ''}</span>
            </div>
            <div className="flex items-center justify-center gap-2">
              {show.rating !== null && show.rating !== undefined ? (
                <Badge color={getScoreBadgeColor()} size="sm">
                  ★ {show.rating.toFixed(2)}
                </Badge>
              ) : (
                <Badge color="blue" size="sm">
                  Upcoming
                </Badge>
              )}
              {show.genre && (
                <span className="text-[10px] text-white/60 truncate max-w-[130px] font-medium">
                  {show.genre.split(',').slice(0, 2).join(', ')}
                </span>
              )}
            </div>
            {/* Tooltip Directional Arrow */}
            {isBottomTooltip ? (
              <div className="absolute bottom-full left-1/2 -translate-x-1/2 -mb-[1px] border-solid border-b-[#12121c]/95 border-b-[7px] border-x-transparent border-x-[7px] border-t-0" />
            ) : (
              <div className="absolute top-full left-1/2 -translate-x-1/2 -mt-[1px] border-solid border-t-[#12121c]/95 border-t-[7px] border-x-transparent border-x-[7px] border-b-0" />
            )}
          </div>
        </div>

        {/* Details Modal on Click */}
        <Modal
          isOpen={isDetailOpen}
          onClose={() => setIsDetailOpen(false)}
          title={show.title}
        >
          <AnimeDetailContent show={show} badgeColor={getScoreBadgeColor()} />
        </Modal>
      </>
    );
  }

  // Full detailed card (used inside Weekly Schedule Feed)
  return (
    <>
      <div
        className={`glass-card rounded-xl p-4 border ${getBorderColor()} flex flex-col sm:flex-row gap-4 items-start sm:items-center justify-between transition-all`}
      >
        <div className="flex items-start gap-4 flex-1 min-w-0">
          {show.image_url ? (
            <img
              src={show.image_url}
              alt={show.title}
              className="w-16 h-22 sm:w-20 sm:h-28 rounded-lg object-cover shadow-lg flex-shrink-0 border border-white/10"
              loading="lazy"
            />
          ) : (
            <div className="w-16 h-22 sm:w-20 sm:h-28 rounded-lg bg-white/5 flex items-center justify-center text-white/30">
              No Art
            </div>
          )}

          <div className="space-y-1.5 min-w-0 flex-1">
            <div className="flex flex-wrap items-center gap-2">
              <span className="inline-flex items-center gap-1 text-xs font-mono text-purple-300 bg-purple-500/10 px-2 py-0.5 rounded border border-purple-500/20">
                <Clock size={12} />
                {show.time} {show.end_time ? `- ${show.end_time}` : ''}
              </span>
              {show.rating !== null && show.rating !== undefined ? (
                <Badge color={getScoreBadgeColor()} size="md">
                  ★ {show.rating.toFixed(2)}
                </Badge>
              ) : (
                <Badge color="blue" size="md">
                  Upcoming
                </Badge>
              )}
            </div>

            <h3 className="text-base sm:text-lg font-bold text-white tracking-wide truncate">
              {show.title}
            </h3>

            {show.genre && (
              <div className="flex flex-wrap gap-1.5">
                {show.genre.split(',').map((g, i) => (
                  <span
                    key={i}
                    className="text-[11px] px-2 py-0.5 rounded-full bg-white/5 text-white/70 border border-white/10"
                  >
                    {g.trim()}
                  </span>
                ))}
              </div>
            )}

            {show.description && (
              <p className="text-xs text-white/60 line-clamp-2 pt-1 leading-relaxed">
                {show.description}
              </p>
            )}
          </div>
        </div>

        <div className="flex sm:flex-col gap-2 w-full sm:w-auto justify-end">
          <button
            onClick={handleOpenDetail}
            className="flex-1 sm:flex-none inline-flex items-center justify-center gap-1 px-3 py-1.5 rounded-lg bg-white/10 hover:bg-white/20 text-xs font-medium text-white transition-colors border border-white/10"
          >
            <Info size={14} />
            Details
          </button>
          {show.mal_url && show.mal_url !== '#' && (
            <a
              href={show.mal_url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex-1 sm:flex-none inline-flex items-center justify-center gap-1 px-3 py-1.5 rounded-lg bg-purple-600/80 hover:bg-purple-600 text-xs font-medium text-white transition-colors"
            >
              <ExternalLink size={14} />
              MAL
            </a>
          )}
        </div>
      </div>

      <Modal
        isOpen={isDetailOpen}
        onClose={() => setIsDetailOpen(false)}
        title={show.title}
      >
        <AnimeDetailContent show={show} badgeColor={getScoreBadgeColor()} />
      </Modal>
    </>
  );
};

const AnimeDetailContent: React.FC<{ show: AnimeShow; badgeColor: any }> = ({
  show,
  badgeColor,
}) => (
  <div className="space-y-4">
    <div className="flex gap-4 items-start">
      {show.image_url && (
        <img
          src={show.image_url}
          alt={show.title}
          className="w-28 h-40 rounded-xl object-cover shadow-xl border border-white/10 flex-shrink-0"
        />
      )}
      <div className="space-y-2 flex-1">
        <div className="flex flex-wrap gap-2 items-center">
          <Badge color={badgeColor} size="md">
            {show.rating ? `Score: ${show.rating.toFixed(2)}` : 'Upcoming'}
          </Badge>
          <span className="text-xs text-purple-300 font-mono bg-purple-500/10 px-2 py-0.5 rounded border border-purple-500/20">
            {show.day}s at {show.time} ({show.duration}m)
          </span>
        </div>
        {show.genre && (
          <div className="flex flex-wrap gap-1.5 pt-1">
            {show.genre.split(',').map((g, idx) => (
              <span
                key={idx}
                className="text-[11px] px-2 py-0.5 rounded bg-white/10 text-white/80 border border-white/10"
              >
                {g.trim()}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>

    <div>
      <h4 className="text-xs uppercase font-semibold text-white/50 tracking-wider mb-1">
        Synopsis
      </h4>
      <p className="text-sm text-white/80 leading-relaxed max-h-60 overflow-y-auto pr-1">
        {show.description || 'No synopsis available for this anime.'}
      </p>
    </div>

    {show.mal_url && show.mal_url !== '#' && (
      <div className="pt-2 border-t border-white/10 flex justify-end">
        <a
          href={show.mal_url}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-purple-600 hover:bg-purple-500 text-sm font-medium text-white transition-colors"
        >
          View on MyAnimeList
          <ExternalLink size={15} />
        </a>
      </div>
    )}
  </div>
);
