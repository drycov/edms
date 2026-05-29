import { Outlet } from "react-router-dom";

export const MainLayout = () => {
  return (
    <div className="flex min-h-screen flex-col bg-background">
      <header className="border-b px-4 py-2">Topbar</header>
      <div className="flex flex-1">
        <aside className="hidden w-64 border-r md:block">Sidebar</aside>
        <main className="flex-1 bg-muted/30 p-4">
          <Outlet />
        </main>
      </div>
    </div>
  );
};

