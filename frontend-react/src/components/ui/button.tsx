import * as React from "react"
import { Slot } from "@radix-ui/react-slot"
import { cn } from "@/lib/utils"

type ButtonVariant = "default" | "destructive" | "outline" | "secondary" | "ghost" | "link" | "success" | "warning"
type ButtonSize = "default" | "sm" | "lg" | "icon"

const variantStyles: Record<ButtonVariant, { base: React.CSSProperties; hover: React.CSSProperties }> = {
  default: {
    base: { backgroundColor: '#7c3aed', color: '#fff', border: '1px solid #7c3aed' },
    hover: { backgroundColor: '#6d28d9', borderColor: '#6d28d9' },
  },
  destructive: {
    base: { backgroundColor: '#e11d48', color: '#fff', border: '1px solid #e11d48' },
    hover: { backgroundColor: '#be123c', borderColor: '#be123c' },
  },
  outline: {
    base: { backgroundColor: '#fff', color: '#334155', border: '1px solid #e2e8f0' },
    hover: { backgroundColor: '#f8fafc', borderColor: '#cbd5e1' },
  },
  secondary: {
    base: { backgroundColor: '#f1f5f9', color: '#475569', border: '1px solid #e2e8f0' },
    hover: { backgroundColor: '#e2e8f0', borderColor: '#cbd5e1' },
  },
  ghost: {
    base: { backgroundColor: 'transparent', color: '#475569', border: '1px solid transparent' },
    hover: { backgroundColor: '#f1f5f9', color: '#0f172a' },
  },
  link: {
    base: { backgroundColor: 'transparent', color: '#7c3aed', border: '1px solid transparent', textDecoration: 'underline' },
    hover: { color: '#6d28d9' },
  },
  success: {
    base: { backgroundColor: '#059669', color: '#fff', border: '1px solid #059669' },
    hover: { backgroundColor: '#047857', borderColor: '#047857' },
  },
  warning: {
    base: { backgroundColor: '#d97706', color: '#fff', border: '1px solid #d97706' },
    hover: { backgroundColor: '#b45309', borderColor: '#b45309' },
  },
}

const sizeStyles: Record<ButtonSize, React.CSSProperties> = {
  default: { height: 38, padding: '0 16px', fontSize: '0.875rem' },
  sm: { height: 34, padding: '0 12px', fontSize: '0.813rem' },
  lg: { height: 42, padding: '0 24px', fontSize: '0.938rem' },
  icon: { height: 38, width: 38, padding: 0 },
}

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  asChild?: boolean
  variant?: ButtonVariant
  size?: ButtonSize
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = "default", size = "sm", asChild = false, style, disabled, ...props }, ref) => {
    const [hovered, setHovered] = React.useState(false)
    const Comp = asChild ? Slot : "button"
    const v = variantStyles[variant]
    const s = sizeStyles[size]

    const computedStyle: React.CSSProperties = {
      display: 'inline-flex',
      alignItems: 'center',
      justifyContent: 'center',
      gap: 6,
      whiteSpace: 'nowrap',
      borderRadius: 8,
      fontWeight: 500,
      cursor: disabled ? 'not-allowed' : 'pointer',
      opacity: disabled ? 0.55 : 1,
      transition: 'all 0.2s cubic-bezier(0.4, 0, 0.2, 1)',
      textDecoration: 'none',
      outline: 'none',
      fontFamily: 'inherit',
      transform: hovered && !disabled ? 'scale(1.02)' : 'scale(1)',
      boxShadow: hovered && !disabled && variant !== 'ghost' && variant !== 'link' ? '0 2px 4px rgba(0,0,0,0.1)' : 'none',
      ...s,
      ...v.base,
      ...(hovered && !disabled ? v.hover : {}),
      ...style,
    }

    return (
      <Comp
        className={cn(className)}
        ref={ref}
        style={computedStyle}
        disabled={disabled}
        onMouseEnter={e => { setHovered(true); props.onMouseEnter?.(e) }}
        onMouseLeave={e => { setHovered(false); props.onMouseLeave?.(e) }}
        {...props}
      />
    )
  }
)
Button.displayName = "Button"

export { Button }
