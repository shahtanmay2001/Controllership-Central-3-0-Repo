import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '@/context/AuthContext'
import {
  LayoutDashboard, ListChecks, Database, ArrowLeftRight,
  AlertCircle, CalendarCheck, FileEdit, BarChart2,
  Settings, LogOut, TrendingUp,
} from 'lucide-react'
import { toast } from 'sonner'
import { useState } from 'react'

const navItems = [
  { section: 'Overview', items: [{ to: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' }] },
  {
    section: 'Activities',
    items: [
      { to: '/activities', icon: ListChecks, label: 'Activities' },
      { to: '/master-data', icon: Database, label: 'Master Data' },
    ],
  },
  {
    section: 'Work Transitions',
    items: [
      { to: '/work-transitions', icon: ArrowLeftRight, label: 'Work Transitions' },
      { to: '/issues', icon: AlertCircle, label: 'Issue Log', sub: true },
    ],
  },
  {
    section: 'Operations',
    items: [
      { to: '/mec', icon: CalendarCheck, label: 'Month End Checklist' },
      { to: '/requests', icon: FileEdit, label: 'Update Requests' },
    ],
  },
  {
    section: 'Insights',
    items: [{ to: '/reports', icon: BarChart2, label: 'Reports' }],
  },
  {
    section: 'Administration',
    items: [{ to: '/admin', icon: Settings, label: 'Admin Operations' }],
  },
]

// Enhanced NavItem with hover effects
function NavItem({ to, icon: Icon, label, sub }: { to: string; icon: any; label: string; sub?: boolean }) {
  const [isHovered, setIsHovered] = useState(false)
  
  return (
    <NavLink
      to={to}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
      style={({ isActive }) => ({
        display: 'flex', alignItems: 'center', gap: 10,
        padding: sub ? '8px 10px 8px 38px' : '9px 12px',
        color: isActive ? '#6d28d9' : isHovered ? '#0f172a' : '#475569',
        textDecoration: 'none',
        fontSize: sub ? '0.775rem' : '0.813rem',
        fontWeight: isActive ? 600 : 500,
        borderRadius: 8,
        transition: 'all 0.2s cubic-bezier(0.4, 0, 0.2, 1)',
        marginBottom: 2,
        background: isActive ? '#f5f3ff' : isHovered ? '#f8fafc' : 'transparent',
        borderLeft: sub ? (isActive ? '2px solid #8b5cf6' : '2px solid transparent') : 'none',
        marginLeft: sub ? 12 : 0,
        transform: isHovered && !isActive ? 'translateX(2px)' : 'translateX(0)',
        boxShadow: isHovered && !isActive ? '0 1px 3px rgba(0,0,0,0.04)' : 'none',
      })}
    >
      {({ isActive }) => (
        <>
          <Icon 
            size={sub ? 14 : 16} 
            color={isActive ? '#7c3aed' : isHovered ? '#6d28d9' : '#94a3b8'} 
            style={{ 
              flexShrink: 0,
              transition: 'all 0.2s cubic-bezier(0.4, 0, 0.2, 1)',
            }} 
          />
          {label}
        </>
      )}
    </NavLink>
  )
}

export function AppLayout() {
  const { userName, userEmail, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = async () => {
    await logout()
    toast.success('Signed out successfully')
    navigate('/login')
  }

  const initials = userName
    ? userName.split(' ').map((n: string) => n[0]).join('').toUpperCase().slice(0, 2)
    : userEmail.slice(0, 2).toUpperCase()

  return (
    <div style={{ display: 'flex', minHeight: '100vh', background: '#fafafa' }}>
      {/* Sidebar */}
      <aside style={{
        position: 'fixed', top: 0, left: 0,
        width: '272px', height: '100vh',
        background: '#ffffff',
        borderRight: '1px solid #e2e8f0',
        display: 'flex', flexDirection: 'column',
        zIndex: 50, overflowY: 'auto',
        fontFamily: 'var(--font-sans)',
      }}>
        {/* Brand */}
        <div style={{ padding: '20px 16px 16px', borderBottom: '1px solid #e2e8f0', flexShrink: 0 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <div style={{
              width: 32, height: 32,
              background: 'linear-gradient(135deg, #8b5cf6, #7c3aed)',
              borderRadius: 8, display: 'flex', alignItems: 'center', justifyContent: 'center',
              flexShrink: 0, boxShadow: '0 2px 6px rgba(139,92,246,0.3)',
            }}>
              <TrendingUp size={16} color='white' />
            </div>
            <span style={{ fontSize: '0.875rem', fontWeight: 600, color: '#0f172a', letterSpacing: '-0.02em' }}>
              Controllership Central
            </span>
          </div>
          <p style={{ fontSize: '0.625rem', color: '#64748b', marginTop: 6, paddingLeft: 42, textTransform: 'uppercase', fontWeight: 500, letterSpacing: '0.08em' }}>
            GFSS Operations
          </p>
        </div>

        {/* Nav */}
        <nav style={{ flex: 1, padding: '16px 12px', overflowY: 'auto' }}>
          {navItems.map((group) => (
            <div key={group.section} style={{ marginBottom: 8 }}>
              <span style={{
                fontSize: '0.625rem', textTransform: 'uppercase', fontWeight: 600,
                letterSpacing: '0.08em', color: '#94a3b8',
                padding: '12px 12px 8px', display: 'block',
              }}>{group.section}</span>
              {group.items.map(({ to, icon, label, sub }) => (
                <NavItem key={to} to={to} icon={icon} label={label} sub={sub} />
              ))}
            </div>
          ))}
        </nav>

        {/* User */}
        <div style={{ padding: 16, borderTop: '1px solid #e2e8f0', background: '#f8fafc', flexShrink: 0 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <div style={{
              width: 36, height: 36, borderRadius: '50%',
              background: 'linear-gradient(135deg, #a78bfa, #7c3aed)',
              color: 'white', display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontSize: '0.813rem', fontWeight: 600, flexShrink: 0,
            }}>{initials}</div>
            <div style={{ flex: 1, minWidth: 0 }}>
              <span style={{ fontSize: '0.813rem', fontWeight: 600, color: '#0f172a', display: 'block', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {userName || 'User'}
              </span>
              <span style={{ fontSize: '0.688rem', color: '#64748b', display: 'block', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {userEmail}
              </span>
            </div>
          </div>
        </div>
        <div style={{ padding: 12, borderTop: '1px solid #e2e8f0', flexShrink: 0 }}>
          <button
            onClick={handleLogout}
            style={{
              display: 'flex', alignItems: 'center', gap: 10,
              padding: '9px 12px', width: '100%',
              color: '#64748b', background: 'transparent', border: 'none',
              fontSize: '0.813rem', fontWeight: 500, borderRadius: 8,
              cursor: 'pointer', transition: 'all 0.15s ease',
              fontFamily: 'var(--font-sans)',
            }}
            onMouseEnter={e => { (e.currentTarget as HTMLButtonElement).style.color = '#f43f5e'; (e.currentTarget as HTMLButtonElement).style.background = '#fff1f2' }}
            onMouseLeave={e => { (e.currentTarget as HTMLButtonElement).style.color = '#64748b'; (e.currentTarget as HTMLButtonElement).style.background = 'transparent' }}
          >
            <LogOut size={16} />
            Sign Out
          </button>
        </div>
      </aside>

      {/* Main */}
      <div style={{ marginLeft: 272, flex: 1, display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
        <main style={{ flex: 1, padding: 24, fontFamily: 'var(--font-sans)' }}>
          <Outlet />
        </main>
      </div>
    </div>
  )
}
