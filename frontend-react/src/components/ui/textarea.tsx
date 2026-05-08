import * as React from "react"
import { cn } from "@/lib/utils"

const textareaBaseStyle: React.CSSProperties = {
  display: 'flex',
  minHeight: 100,
  width: '100%',
  borderRadius: 8,
  border: '1px solid #e2e8f0',
  backgroundColor: '#fff',
  padding: '10px 12px',
  fontSize: '0.875rem',
  color: '#0f172a',
  lineHeight: 1.6,
  transition: 'border-color 0.15s, box-shadow 0.15s',
  outline: 'none',
  resize: 'vertical',
}

const Textarea = React.forwardRef<HTMLTextAreaElement, React.TextareaHTMLAttributes<HTMLTextAreaElement>>((
  { className, style, onFocus, onBlur, ...props }, ref
) => {
  const [focused, setFocused] = React.useState(false)
  return (
    <textarea
      className={cn(className)}
      style={{
        ...textareaBaseStyle,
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
Textarea.displayName = "Textarea"

export { Textarea }
