import { ScheduleResponse, SeasonInfo, UserProfile } from '../types/anime';

const API_BASE = '/api';

export async function fetchCurrentSeason(): Promise<SeasonInfo> {
  const res = await fetch(`${API_BASE}/season/current`);
  if (!res.ok) throw new Error('Failed to fetch current season');
  return res.json();
}

export async function fetchSeasonalSchedule(
  year: number,
  season: string,
  timezone: string
): Promise<ScheduleResponse> {
  const params = new URLSearchParams({
    year: year.toString(),
    season: season.toLowerCase(),
    timezone,
  });
  const res = await fetch(`${API_BASE}/schedule/seasonal?${params}`);
  if (!res.ok) throw new Error('Failed to fetch seasonal schedule');
  return res.json();
}

export async function fetchUserSchedule(
  username: string,
  status: string,
  token: string,
  timezone: string
): Promise<ScheduleResponse> {
  const params = new URLSearchParams({
    username,
    status,
    timezone,
  });
  const res = await fetch(`${API_BASE}/schedule/user?${params}`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
  if (!res.ok) throw new Error('Failed to fetch user watchlist schedule');
  return res.json();
}

export async function getAuthLoginUrl(redirectUri: string): Promise<{ auth_url: string; code_verifier: string; state: string }> {
  const res = await fetch(`${API_BASE}/auth/login?redirect_uri=${encodeURIComponent(redirectUri)}`);
  if (!res.ok) throw new Error('Failed to initialize login flow');
  return res.json();
}

export async function exchangeAuthToken(
  code: string,
  codeVerifier: string,
  redirectUri: string
): Promise<{ access_token: string }> {
  const res = await fetch(`${API_BASE}/auth/token`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      code,
      code_verifier: codeVerifier,
      redirect_uri: redirectUri,
    }),
  });
  if (!res.ok) throw new Error('Failed to exchange authorization token');
  return res.json();
}

export async function fetchUserProfile(token: string): Promise<UserProfile> {
  const res = await fetch(`${API_BASE}/auth/user`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!res.ok) throw new Error('Failed to fetch user profile');
  return res.json();
}
