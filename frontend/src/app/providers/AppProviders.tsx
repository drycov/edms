import type { ReactNode } from "react";
import { QueryClientProvider } from "@tanstack/react-query";
import { ReactQueryDevtools } from "@tanstack/react-query-devtools";
import { I18nextProvider } from "react-i18next";
import { Toaster } from "sonner";
import { queryClient } from "@shared/api/queryClient";
import { i18n } from "@shared/lib/i18n";
import { ThemeProvider } from "@shared/ui/theme/ThemeProvider";
import { AuthSessionInitializer } from "@features/auth/ui/AuthSessionInitializer";

type AppProvidersProps = {
  children: ReactNode;
};

export const AppProviders = ({ children }: AppProvidersProps) => {
  return (
    <I18nextProvider i18n={i18n}>
      <QueryClientProvider client={queryClient}>
        <ThemeProvider>
          <AuthSessionInitializer />
          {children}
          <Toaster richColors closeButton />
        </ThemeProvider>
        <ReactQueryDevtools initialIsOpen={false} />
      </QueryClientProvider>
    </I18nextProvider>
  );
};

