'use client'

import { forwardRef } from 'react'
import { clsx } from 'clsx'

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'default' | 'ghost'
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, disabled, variant = 'default', ...props }, ref) => (
    <button
      className={clsx(
        'inline-flex items-center justify-center rounded-md px-4 py-2 text-sm font-medium',
        'disabled:pointer-events-none disabled:opacity-50',
        variant === 'ghost' && 'bg-transparent hover:bg-muted',
        variant === 'default' && 'bg-primary text-primary-foreground hover:bg-primary/90',
        className
      )}
      disabled={disabled}
      ref={ref}
      {...props}
    />
  )
)
Button.displayName = 'Button'