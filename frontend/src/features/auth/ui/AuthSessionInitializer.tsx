import { useEffect } from "react";
import { useAuthStore } from "@app/store/authStore";

export const AuthSessionInitializer = () => {
  const accessToken = useAuthStore((s) => s.accessToken);

  useEffect(() => {
    // TODO: implement silent refresh using refreshToken + authApi.refresh
    if (!accessToken) {
      return;
    }
  }, [accessToken]);

  return null;
};

