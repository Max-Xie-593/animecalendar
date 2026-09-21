import React from 'react';

export interface BadgeProps {
  color?: 'green' | 'yellow' | 'red' | 'blue' | 'purple' | 'default';
  size?: 'sm' | 'md';
  children: React.ReactNode;
  className?: string;
}

export const Badge: React.FC<BadgeProps> = ({
  color = 'default',
  size = 'md',
  children,
  className = '',
}) => {
  const sizeStyles = {
    sm: 'px-1.5 py-0.5 text-[10px] font-semibold',
    md: 'px-2 py-0.5 text-xs font-semibold',
  }[size];

  const colorStyles = {
    green: 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40',
    yellow: 'bg-amber-500/20 text-amber-300 border border-amber-500/40',
    red: 'bg-rose-500/20 text-rose-300 border border-rose-500/40',
    blue: 'bg-sky-500/20 text-sky-300 border border-sky-500/40',
    purple: 'bg-purple-500/20 text-purple-300 border border-purple-500/40',
    default: 'bg-white/10 text-white/80 border border-white/10',
  }[color];

  return (
    <span
      className={`inline-flex items-center justify-center rounded-md font-mono tracking-tight ${sizeStyles} ${colorStyles} ${className}`}
    >
      {children}
    </span>
  );
};
