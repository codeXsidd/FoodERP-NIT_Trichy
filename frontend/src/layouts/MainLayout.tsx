import type { ReactNode } from 'react';
import Header from '../components/Header';

type Props = { children: ReactNode };

export default function MainLayout({ children }: Props) {
  return (
    <div className="min-h-screen bg-slate-50">
      <Header />
      <main className="mx-auto max-w-7xl px-5 py-9 sm:px-8 sm:py-12">{children}</main>
      <footer className="border-t border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-col gap-1 px-5 py-5 text-xs text-slate-500 sm:flex-row sm:items-center sm:justify-between sm:px-8">
          <span>FoodERP · Development foundation</span>
          <span>Local SQLite database · No cloud database required</span>
        </div>
      </footer>
    </div>
  );
}
