import React from 'react';

interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: 'default' | 'success' | 'warning' | 'danger' | 'info';
  size?: 'sm' | 'md';
}

export function Badge({ variant = 'default', size = 'sm', className = '', children, ...props }: BadgeProps) {
  const variants: Record<string, string> = {
    default: 'bg-secondary text-secondary-foreground',
    success: 'bg-healthy text-healthy-foreground',
    warning: 'bg-warning text-warning-foreground',
    danger: 'bg-critical text-critical-foreground',
    info: 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200',
  };
  const sizes: Record<string, string> = {
    sm: 'px-2 py-0.5 text-[11px]',
    md: 'px-3 py-1 text-xs',
  };
  return (
    <span
      className={`inline-flex items-center rounded-full font-semibold ${variants[variant]} ${sizes[size]} ${className}`}
      {...props}
    >
      {children}
    </span>
  );
}
