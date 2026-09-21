import React from 'react';
import { SeasonType } from '../../types/anime';

export interface SeasonalBackgroundProps {
  season: SeasonType;
}

export const SeasonalBackground: React.FC<SeasonalBackgroundProps> = ({ season }) => {
  const bgMap: Record<SeasonType, string> = {
    winter: '/images/winter.png',
    spring: '/images/spring.png',
    summer: '/images/summer.png',
    fall: '/images/fall.png',
  };

  const bgUrl = bgMap[season] || bgMap.winter;

  return (
    <div className="fixed inset-0 pointer-events-none -z-10 overflow-hidden">
      {/* Background wallpaper */}
      <div
        className="absolute inset-0 bg-cover bg-center bg-fixed transition-all duration-700 transform scale-105"
        style={{
          backgroundImage: `url(${bgUrl})`,
        }}
      />

      {/* Dark tint & frosted blur layer */}
      <div className="absolute inset-0 bg-[#0d0d14]/85 backdrop-blur-[2px]" />

      {/* Subtle seasonal ambient gradient glow */}
      {season === 'winter' && (
        <div className="absolute -top-40 -left-40 w-96 h-96 bg-cyan-500/10 rounded-full blur-3xl pointer-events-none" />
      )}
      {season === 'spring' && (
        <div className="absolute -top-40 -left-40 w-96 h-96 bg-pink-500/10 rounded-full blur-3xl pointer-events-none" />
      )}
      {season === 'summer' && (
        <div className="absolute -top-40 -left-40 w-96 h-96 bg-amber-500/10 rounded-full blur-3xl pointer-events-none" />
      )}
      {season === 'fall' && (
        <div className="absolute -top-40 -left-40 w-96 h-96 bg-orange-500/10 rounded-full blur-3xl pointer-events-none" />
      )}
    </div>
  );
};
