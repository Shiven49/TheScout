// Thin fetch wrapper around the Spring Boot API.
// Dev: Vite proxies /api -> http://localhost:8080 (see vite.config.ts).

import type { Club, ScoutRequest, ScoutResponse } from '@/types/scout';

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? '/api';

export async function fetchClubs(): Promise<Club[]> {
  const res = await fetch(`${BASE_URL}/clubs`);
  if (!res.ok) throw new Error(`Failed to load clubs: ${res.status}`);
  return res.json();
}

export async function runScout(request: ScoutRequest): Promise<ScoutResponse> {
  const res = await fetch(`${BASE_URL}/scout`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(request),
  });
  if (!res.ok) {
    // 422 = TCO/PSR violation — surfaced distinctly in the UI
    throw new Error(`Scout request failed: ${res.status}`);
  }
  return res.json();
}
