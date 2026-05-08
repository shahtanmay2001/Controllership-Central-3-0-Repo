import { useState, FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '@/context/AuthContext'
import { Loader2, Database, ArrowLeftRight, AlertCircle, BarChart2, Zap } from 'lucide-react'
import { toast } from 'sonner'

export default function LoginPage() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    if (!email || !password) { toast.error('Please fill in all fields'); return }
    setLoading(true)
    try {
      await login(email, password)
      toast.success('Signed in successfully')
      navigate('/dashboard')
    } catch (err: any) {
      toast.error(err.message || 'Sign in failed')
    } finally {
      setLoading(false)
    }
  }

  const handleDemoLogin = () => {
    setEmail('De la Cruz, Anabell')
    setPassword('demo123')
  }

  const features = [
    { icon: Database, text: 'Manage 200,000+ financial activities across sites' },
    { icon: ArrowLeftRight, text: 'Track work transitions and knowledge transfer' },
    { icon: AlertCircle, text: 'Intelligent issue routing with SLA management' },
    { icon: BarChart2, text: 'Real-time dashboards and analytics' },
  ]

  return (
    <div style={{ display: 'flex', height: '100vh', fontFamily: 'var(--font-sans)' }}>
      {/* Left - Branding */}
      <div style={{
        flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'center',
        padding: '48px 56px',
        background: 'linear-gradient(135deg, #4338ca 0%, #6d28d9 50%, #8b5cf6 100%)',
        color: 'white', position: 'relative', overflow: 'hidden',
      }}>
        {/* Decorative circles */}
        <div style={{ position: 'absolute', top: -80, right: -80, width: 400, height: 400, borderRadius: '50%', background: 'rgba(255,255,255,0.05)' }} />
        <div style={{ position: 'absolute', bottom: -100, left: -60, width: 300, height: 300, borderRadius: '50%', background: 'rgba(255,255,255,0.04)' }} />

        <div style={{ position: 'relative', zIndex: 1, maxWidth: 420 }}>
          {/* Logo */}
          <div style={{
            width: 56, height: 56, borderRadius: 14, marginBottom: 24,
            background: 'rgba(255,255,255,0.15)', backdropFilter: 'blur(10px)',
            border: '1px solid rgba(255,255,255,0.15)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
          }}>
            <svg width='24' height='24' viewBox='0 0 24 24' fill='none' stroke='white' strokeWidth='2' strokeLinecap='round' strokeLinejoin='round'>
              <polyline points='22 7 13.5 15.5 8.5 10.5 2 17' />
              <polyline points='16 7 22 7 22 13' />
            </svg>
          </div>
          <h1 style={{ fontSize: '1.75rem', fontWeight: 700, marginBottom: 8, letterSpacing: '-0.03em' }}>
            Controllership Central
          </h1>
          <p style={{ color: 'rgba(255,255,255,0.75)', fontSize: '0.938rem', marginBottom: 36, lineHeight: 1.6 }}>
            Modern enterprise platform for Global Financial Shared Services operations management.
          </p>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
            {features.map(({ icon: Icon, text }) => (
              <div key={text} style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
                <div style={{
                  width: 36, height: 36, borderRadius: 8, flexShrink: 0,
                  background: 'rgba(255,255,255,0.12)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                }}>
                  <Icon size={16} color='white' />
                </div>
                <span style={{ fontSize: '0.875rem', color: 'rgba(255,255,255,0.85)', lineHeight: 1.4 }}>{text}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Right - Form */}
      <div style={{
        width: 480, display: 'flex', flexDirection: 'column', justifyContent: 'center',
        padding: '48px 48px',
        background: '#ffffff', overflowY: 'auto',
      }}>
        <div style={{ maxWidth: 360, margin: '0 auto', width: '100%' }}>
          <h2 style={{ fontSize: '1.375rem', fontWeight: 700, color: '#0f172a', marginBottom: 4, letterSpacing: '-0.02em' }}>
            Welcome back
          </h2>
          <p style={{ fontSize: '0.875rem', color: '#64748b', marginBottom: 28 }}>
            Sign in to your account to continue
          </p>

          <form onSubmit={handleSubmit}>
            <div style={{ marginBottom: 16 }}>
              <label style={{ display: 'block', fontSize: '0.75rem', fontWeight: 600, color: '#475569', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: 6 }}>
                Email or Employee Name
              </label>
              <input
                type='text'
                placeholder='Name or email'
                value={email}
                onChange={e => setEmail(e.target.value)}
                autoComplete='email'
                required
                style={{
                  width: '100%', height: 38, padding: '0 12px',
                  border: '1px solid #e2e8f0', borderRadius: 8,
                  fontSize: '0.875rem', color: '#0f172a',
                  fontFamily: 'var(--font-sans)',
                  outline: 'none', transition: 'border-color 0.15s',
                  background: '#fff',
                }}
                onFocus={e => { e.target.style.borderColor = '#8b5cf6'; e.target.style.boxShadow = '0 0 0 3px rgba(139,92,246,0.1)' }}
                onBlur={e => { e.target.style.borderColor = '#e2e8f0'; e.target.style.boxShadow = 'none' }}
              />
            </div>
            <div style={{ marginBottom: 20 }}>
              <label style={{ display: 'block', fontSize: '0.75rem', fontWeight: 600, color: '#475569', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: 6 }}>
                Password
              </label>
              <input
                type='password'
                placeholder='Enter your password'
                value={password}
                onChange={e => setPassword(e.target.value)}
                autoComplete='current-password'
                required
                style={{
                  width: '100%', height: 38, padding: '0 12px',
                  border: '1px solid #e2e8f0', borderRadius: 8,
                  fontSize: '0.875rem', color: '#0f172a',
                  fontFamily: 'var(--font-sans)',
                  outline: 'none', transition: 'border-color 0.15s',
                  background: '#fff',
                }}
                onFocus={e => { e.target.style.borderColor = '#8b5cf6'; e.target.style.boxShadow = '0 0 0 3px rgba(139,92,246,0.1)' }}
                onBlur={e => { e.target.style.borderColor = '#e2e8f0'; e.target.style.boxShadow = 'none' }}
              />
            </div>
            <button
              type='submit'
              disabled={loading}
              style={{
                width: '100%', height: 40,
                background: loading ? '#a78bfa' : '#7c3aed',
                color: 'white', border: 'none', borderRadius: 8,
                fontSize: '0.875rem', fontWeight: 600, cursor: loading ? 'not-allowed' : 'pointer',
                display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8,
                fontFamily: 'var(--font-sans)', transition: 'background 0.15s',
              }}
              onMouseEnter={e => { if (!loading) (e.currentTarget as HTMLButtonElement).style.background = '#6d28d9' }}
              onMouseLeave={e => { if (!loading) (e.currentTarget as HTMLButtonElement).style.background = '#7c3aed' }}
            >
              {loading && <Loader2 size={16} style={{ animation: 'spin 1s linear infinite' }} />}
              Sign In
            </button>
          </form>

          <div style={{ marginTop: 16, textAlign: 'center' }}>
            <button
              type='button'
              onClick={() => alert('Contact your administrator for password reset')}
              style={{ background: 'none', border: 'none', color: '#7c3aed', fontSize: '0.813rem', cursor: 'pointer', fontFamily: 'var(--font-sans)' }}
            >
              Forgot your password?
            </button>
          </div>

          {/* Demo Mode */}
          <div style={{
            marginTop: 20, padding: '14px 16px',
            background: '#f0f9ff', borderRadius: 10,
            border: '1px solid #bae6fd',
          }}>
            <p style={{ fontSize: '0.75rem', color: '#0369a1', fontWeight: 600, marginBottom: 4 }}>
              Demo Mode
            </p>
            <p style={{ fontSize: '0.75rem', color: '#075985', marginBottom: 10, lineHeight: 1.5 }}>
              Enter any employee email from the system (e.g. an email from the Employee CSV). Password can be anything.
            </p>
            <button
              type='button'
              onClick={handleDemoLogin}
              style={{
                display: 'inline-flex', alignItems: 'center', gap: 6,
                height: 32, padding: '0 12px',
                background: 'transparent', border: '1px solid #93c5fd',
                borderRadius: 8, color: '#1d4ed8',
                fontSize: '0.75rem', fontWeight: 500, cursor: 'pointer',
                fontFamily: 'var(--font-sans)', transition: 'all 0.15s',
              }}
              onMouseEnter={e => { (e.currentTarget as HTMLButtonElement).style.background = '#eff6ff' }}
              onMouseLeave={e => { (e.currentTarget as HTMLButtonElement).style.background = 'transparent' }}
            >
              <Zap size={12} />
              Quick Demo Login
            </button>
          </div>

          <p style={{ marginTop: 40, textAlign: 'center', fontSize: '0.75rem', color: '#94a3b8' }}>
            &copy; 2026 Eaton GFSS &middot; Version 2.0.0
          </p>
        </div>
      </div>

      <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
    </div>
  )
}
