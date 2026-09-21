import { SeasonType } from '../types/anime';

export function getCurrentSeasonAndYear(): { season: SeasonType; year: number } {
  const now = new Date();
  const month = now.getMonth() + 1; // 1-12
  const year = now.getFullYear();
  let season: SeasonType = 'winter';
  if (month >= 1 && month <= 3) season = 'winter';
  else if (month >= 4 && month <= 6) season = 'spring';
  else if (month >= 7 && month <= 9) season = 'summer';
  else season = 'fall';
  return { season, year };
}
