import { Boxes, Leaf } from 'lucide-react';

export default function Header() {
  return (
    <header className="border-b border-white/10 bg-navy-950 text-white">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4 sm:px-8">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-500/20 text-blue-300">
            <Boxes size={22} />
          </div>
          <div>
            <div className="text-lg font-semibold tracking-wide">FoodERP</div>
            <div className="text-xs text-slate-400">Order-to-Audit Management</div>
          </div>
        </div>
        <div className="hidden items-center gap-2 rounded-full border border-white/10 px-3 py-2 text-xs text-slate-300 sm:flex">
          <Leaf size={14} className="text-emerald-400" />
          CDI · NIT Tiruchirappalli
        </div>
      </div>
    </header>
  );
}
