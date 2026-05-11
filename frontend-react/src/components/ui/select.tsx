import * as React from "react"
import { cn } from "@/lib/utils"

const selectBaseStyle: React.CSSProperties = {
  display: 'flex',
  height: 38,
  width: '100%',
  borderRadius: 8,
  border: '1px solid #e2e8f0',
  backgroundColor: '#fff',
  padding: '0 12px',
  fontSize: '0.875rem',
  color: '#0f172a',
  transition: 'all 0.2s cubic-bezier(0.4, 0, 0.2, 1)',
  outline: 'none',
  cursor: 'pointer',
  appearance: 'none',
  backgroundImage: `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%2364748b' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m6 9 6 6 6-6'/%3E%3C/svg%3E")`,
  backgroundRepeat: 'no-repeat',
  backgroundPosition: 'right 12px center',
  paddingRight: 32,
}

const Select = React.forwardRef<HTMLSelectElement, React.SelectHTMLAttributes<HTMLSelectElement>>((
  { className, children, style, onFocus, onBlur, onMouseEnter, onMouseLeave, ...props }, ref
) => {
  const [focused, setFocused] = React.useState(false)
  const [hovered, setHovered] = React.useState(false)
  return (
    <select
      className={cn(className)}
      style={{
        ...selectBaseStyle,
        borderColor: focused ? '#8b5cf6' : hovered ? '#cbd5e1' : '#e2e8f0',
        boxShadow: focused ? '0 0 0 3px rgba(139, 92, 246, 0.1)' : 'none',
        ...style,
      }}
      onFocus={e => { setFocused(true); onFocus?.(e) }}
      onBlur={e => { setFocused(false); onBlur?.(e) }}
      onMouseEnter={e => { setHovered(true); onMouseEnter?.(e) }}
      onMouseLeave={e => { setHovered(false); onMouseLeave?.(e) }}
      ref={ref}
      {...props}
    >
      {children}
    </select>
  )
})
Select.displayName = "Select"

export { Select }
