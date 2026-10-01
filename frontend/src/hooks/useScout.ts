// React Query hooks. Clubs are fetched once and cached; scout runs are a
// user-triggered mutation since each call is expensive.

import { useMutation, useQuery } from '@tanstack/react-query';
import { fetchClubs, runScout } from '@/api/client';
import { useScoutStore } from '@/store/scoutStore';

export function useClubs() {
  return useQuery({ queryKey: ['clubs'], queryFn: fetchClubs, staleTime: Infinity });
}

export function useScout() {
  const { club, positionCode, constraints } = useScoutStore();
  return useMutation({
    mutationFn: () =>
      runScout({
        clubId: club!.id,
        positionCode: positionCode!,
        constraints,
      }),
  });
}
