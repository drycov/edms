import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { TokenResponse } from "@features/auth/model/authTypes";

type AuthState = {
  accessToken: string | null;
  refreshToken: string | null;
  isAuthenticated: boolean;
  setTokens: (tokens: TokenResponse) => void;
  clear: () => void;
};

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      accessToken: null,
      refreshToken: null,
      isAuthenticated: false,
      setTokens: (tokens) =>
        set({
          accessToken: tokens.access_token,
          refreshToken: tokens.refresh_token,
          isAuthenticated: true
        }),
      clear: () =>
        set({
          accessToken: null,
          refreshToken: null,
          isAuthenticated: false
        })
    }),
    {
      name: "dms.auth"
    }
  )
);

