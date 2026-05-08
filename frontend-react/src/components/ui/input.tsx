import * as React from "react"
import { cn } from "@/lib/utils"

const inputBaseStyle: React.CSSProperties = {
  display: 'flex',
  height: 38,
  width: '100%',
  borderRadius: 8,
  border: '1px solid #e2e8f0',
  backgroundColor: '#fff',
  padding: '0 12px',
  fontSize: '0.875rem',
  color: '#0f172a',
  transition: 'border-color 0.15s, box-shadow 0.15s',
  outline: 'none',
}

const Input = React.forwardRef<HTMLInputElement, React.InputHTMLAttributes<HTMLInputElement>>((
  { className, type, style, onFocus, onBlur, ...props }, ref
) => {
  const [focused, setFocused] = React.useState(false)
  return (
    <input
      type={type}
      className={cn(className)}
      style={{
        ...inputBaseStyle,
        borderColor: focused ? '#8b5cf6' : '#e2e8f0',
        boxShadow: focused ? '0 0 0 3px rgba(139, 92, 246, 0.1)' : 'none',
        ...style,
      }}
      onFocus={e => { setFocused(true); onFocus?.(e) }}
      onBlur={e => { setFocused(false); onBlur?.(e) }}
      ref={ref}
      {...props}
    />
  )
})
Input.displayName = "Input"

export { Input }
