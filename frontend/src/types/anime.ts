export interface AnimeShow {
  id?: number;
  title: string;
  day: string;
  time: string;
  end_time?: string;
  duration: number;
  description?: string;
  genre?: string;
  image_url?: string;
  color_class?: string;
  rating?: number | null;
  mal_url?: string;
  // Layout coordinates computed by layout_service
  top?: number;
  col_idx?: number;
  max_cols?: number;
  left_pct?: number;
  width_pct?: number;
}

export type ScheduleMap = Record<string, AnimeShow[]>;

export interface ScheduleResponse {
  year: number;
  season: string;
  timezone: string;
  schedule: ScheduleMap;
  daily_max_cols: Record<string, number>;
  total_shows: number;
}

export interface SeasonInfo {
  year: number;
  season: string;
}

export interface UserProfile {
  id: number;
  name: string;
  picture?: string;
}

export type ViewMode = 'calendar' | 'schedule' | 'timeline';

export type SeasonType = 'winter' | 'spring' | 'summer' | 'fall';

export type WatchlistStatus = 'watching' | 'plan_to_watch';
