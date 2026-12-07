import { cn } from '../../utils/cn';

export function Card({ children, className }) {
  return (
    <div className={cn('rounded-2xl border border-slate-200 bg-white p-5 shadow-xs', className)}>
      {children}
    </div>
  );
}
