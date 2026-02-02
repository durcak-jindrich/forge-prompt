import React from 'react';
import { Link } from 'react-router-dom';
import { PlusCircle } from 'lucide-react';
import { ThemeProvider } from '@/components/theme-provider'; // For dark mode toggle
import { ModeToggle } from '@/components/mode-toggle'; // Dark mode toggle component

interface LayoutProps {
  children: React.ReactNode;
}

export const Layout: React.FC<LayoutProps> = ({ children }) => {
  return (
    <ThemeProvider defaultTheme="dark" storageKey="vite-ui-theme">
      <div className="flex flex-col min-h-screen">
        <header className="sticky top-0 z-40 w-full border-b bg-background">
          <div className="container flex h-16 items-center space-x-4 sm:justify-between sm:space-x-0">
            <div className="flex gap-6 md:gap-10">
              <Link to="/" className="flex items-center space-x-2">
                <span className="inline-block font-bold">Prompt Forge</span>
              </Link>
            </div>
            <div className="flex flex-1 items-center justify-end space-x-4">
              <nav className="flex items-center space-x-1">
                <Link
                  to="/create"
                  className="inline-flex items-center justify-center whitespace-nowrap rounded-md text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:pointer-events-none disabled:opacity-50 hover:bg-accent hover:text-accent-foreground h-9 px-4 py-2"
                >
                  <PlusCircle className="mr-2 h-4 w-4" /> New Prompt
                </Link>
                <ModeToggle />
              </nav>
            </div>
          </div>
        </header>
        <main className="flex-1 container py-6">
          {children}
        </main>
      </div>
    </ThemeProvider>
  );
};
