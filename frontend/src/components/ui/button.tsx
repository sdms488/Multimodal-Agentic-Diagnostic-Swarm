import React from 'react';

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'default' | 'outline' | 'ghost' | 'destructive' | 'secondary';
  size?: 'sm' | 'md' | 'lg' | 'icon';
}

export function Button({ variant = 'default', size = 'md', className = '', children, ...props }: ButtonProps) {
  const base = 'inline-flex items-center justify-center gap-2 font-semibold rounded-lg transition-colors focus:outline-none focus:ring-2 focus:ring-offset-2 disabled:opacity-50 disabled:pointer-events-none';
  const variants: Record<string, string> = {
    default: 'bg-primary text-primary-foreground hover:opacity-90 focus:ring-primary',
    outline: 'border border-border bg-transparent text-foreground hover:bg-secondary focus:ring-primary',
    ghost: 'bg-transparent text-foreground hover:bg-secondary',
    destructive: 'bg-destructive text-destructive-foreground hover:opacity-90 focus:ring-destructive',
    secondary: 'bg-secondary text-secondary-foreground hover:opacity-80 focus:ring-secondary',
  };
  const sizes: Record<string, string> = {
    sm: 'px-3 py-1.5 text-xs',
    md: 'px-4 py-2 text-sm',
    lg: 'px-6 py-3 text-base',
    icon: 'h-9 w-9 p-0',
  };
  return (
    <button className={`${base} ${variants[variant]} ${sizes[size]} ${className}`} {...props}>
      {children}
    </button>
  );
}
