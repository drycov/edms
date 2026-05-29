import { Suspense, lazy } from "react";
import { Route, Routes } from "react-router-dom";
import { MainLayout } from "@app/layouts/MainLayout";
import { AuthLayout } from "@app/layouts/AuthLayout";
import { ProtectedRoute } from "@app/router/ProtectedRoute";
import { AppErrorBoundary } from "@app/router/AppErrorBoundary";
import { AppFallback } from "@app/router/AppFallback";

const DashboardPage = lazy(() => import("@pages/dashboard/DashboardPage"));
const LoginPage = lazy(() => import("@pages/auth/LoginPage"));

export const AppRouter = () => {
  return (
    <AppErrorBoundary>
      <Suspense fallback={<AppFallback />}>
        <Routes>
          <Route element={<AuthLayout />}>
            <Route path="/auth/login" element={<LoginPage />} />
          </Route>

          <Route
            path="/"
            element={
              <ProtectedRoute>
                <MainLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<DashboardPage />} />
            {/* TODO: add lazy-loaded routes for all modules/pages */}
          </Route>
        </Routes>
      </Suspense>
    </AppErrorBoundary>
  );
};

