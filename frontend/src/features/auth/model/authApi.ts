import { httpClient } from "@shared/api/httpClient";
import type { LoginRequest, TokenResponse } from "./authTypes";

export const authApi = {
  login: async (data: LoginRequest): Promise<TokenResponse> => {
    const response = await httpClient.post<TokenResponse>("/auth/login", data);
    return response.data;
  },
  refresh: async (refreshToken: string): Promise<TokenResponse> => {
    const response = await httpClient.post<TokenResponse>("/auth/refresh", {
      refresh_token: refreshToken
    });
    return response.data;
  }
};

