import { useEffect, useRef, useState } from 'react';
import { Search, X } from 'lucide-react';

import { cn } from '../../utils/cn';

/**
 * Compact search icon button that expands into an inline search input when clicked.
 */
export function ExpandableSearch({
  value,
  onChange,
  onClear,
  placeholder = 'Search...',
  ariaLabel = 'Search',
  expandedWidthClass = 'w-full sm:w-72 md:w-80',
  className = '',
}) {
  const [isOpen, setIsOpen] = useState(Boolean(value));
  const inputRef = useRef(null);
  const expanded = isOpen || Boolean(value);

  useEffect(() => {
    if (isOpen && inputRef.current) {
      inputRef.current.focus();
    }
  }, [isOpen]);

  function handleClose() {
    if (value) {
      if (onClear) {
        onClear();
      } else {
        onChange('');
      }
    }
    setIsOpen(false);
  }

  if (!expanded) {
    return (
      <button
        type="button"
        onClick={() => setIsOpen(true)}
        aria-label={ariaLabel}
        title={ariaLabel}
        className={cn(
          'inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-slate-300 bg-white text-slate-600 shadow-xs transition-all hover:border-teal-500 hover:bg-teal-50/60 hover:text-teal-700 focus:border-teal-600 focus:outline-none focus:ring-2 focus:ring-teal-100 cursor-pointer dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300 dark:hover:border-teal-500 dark:hover:bg-slate-800 dark:hover:text-teal-300',
          className,
        )}
      >
        <Search className="h-4 w-4" />
      </button>
    );
  }

  return (
    <div className={cn('relative transition-all duration-200', expandedWidthClass, className)}>
      <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-teal-600 dark:text-teal-400" />
      <input
        ref={inputRef}
        type="search"
        aria-label={ariaLabel}
        placeholder={placeholder}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onBlur={() => {
          if (!value.trim()) {
            setIsOpen(false);
          }
        }}
        onKeyDown={(e) => {
          if (e.key === 'Escape') {
            handleClose();
          }
        }}
        className="block h-10 w-full rounded-xl border border-teal-500 bg-white pl-9 pr-9 py-2 text-xs sm:text-sm text-slate-900 placeholder:text-slate-400 shadow-xs focus:border-teal-600 focus:outline-none focus:ring-2 focus:ring-teal-100 dark:border-teal-600 dark:bg-slate-900 dark:text-slate-100"
      />
      <button
        type="button"
        onMouseDown={(e) => e.preventDefault()}
        onClick={handleClose}
        aria-label="Close search"
        title="Close search"
        className="absolute right-2 top-1/2 -translate-y-1/2 rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700 dark:hover:bg-slate-800 dark:hover:text-slate-200 cursor-pointer"
      >
        <X className="h-4 w-4" />
      </button>
    </div>
  );
}
