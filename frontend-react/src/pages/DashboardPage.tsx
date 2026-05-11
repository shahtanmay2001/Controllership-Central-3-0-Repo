import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '@/lib/api'
import {
  ListChecks, ArrowLeftRight, AlertCircle, Building2,
  ArrowRight, Loader2, ArrowUp, ArrowDown, Clock,
  PieChart, BarChart3, Clock3, Inbox,
} from 'lucide-react'
import { toast } from 'sonner'
import { Chart, registerables } from 'chart.js'

Chart.register(...registerables)

/* Status badge matching original getStatusBadge() from utils.js */
const badgeStyles: Record<string, { bg: string; color: string; border: string }> = {
  Pending:        { bg: '#fffbeb', color: '#92400e', border: '#fcd34d' },
  'In Progress':  { bg: '#f0f9ff', color: '#0369a1', border: '#7dd3fc' },
  Completed:      { bg: '#ecfdf5', color: '#047857', border: '#a7f3d0' },
  Approved:       { bg: '#ecfdf5', color: '#047857', border: '#a7f3d0' },
  Rejected:       { bg: '#fff1f2', color: '#be123c', border: '#fda4af' },
  'Not Started':  { bg: '#f1f5f9', color: '#475569', border: '#e2e8f0' },
  Submitted:      { bg: '#fffbeb', color: '#92400e', border: '#fcd34d' },
  'Go-Live Ready':{ bg: '#ecfdf5', color: '#047857', border: '#a7f3d0' },
  Active:         { bg: '#ecfdf5', color: '#047857', border: '#a7f3d0' },
  Inactive:       { bg: '#f1f5f9', color: '#475569', border: '#e2e8f0' },
  'In Transition':{ bg: '#fffbeb', color: '#92400e', border: '#fcd34d' },
}

function StatusBadge({ status }: { status: string }) {
  const s = badgeStyles[status] || { bg: '#f1f5f9', color: '#475569', border: '#e2e8f0' }
  return (
    <span style={{
      display: 'inline-flex', alignItems: 'center',
      padding: '3px 8px', borderRadius: 9999,
      fontSize: '0.688rem', fontWeight: 500, letterSpacing: '0.01em',
      whiteSpace: 'nowrap',
      background: s.bg, color: s.color,
      border: `1px solid ${s.border}`,
    }}>
      {status || '-'}
    </span>
  )
}

/* Stat trend sub-line */
function StatTrend({ icon: Icon, text, variant }: {
  icon: typeof ArrowUp; text: string; variant: 'up' | 'down' | 'amber'
}) {
  const color = variant === 'up' ? '#059669' : variant === 'down' ? '#f43f5e' : '#f59e0b'
  return (
    <div style={{
      fontSize: '0.688rem', fontWeight: 600, marginTop: 6,
      display: 'flex', alignItems: 'center', gap: 4, color,
    }}>
      <Icon size={11} />
      {text}
    </div>
  )
}

export default function DashboardPage() {
  const [stats, setStats] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const regionChartRef = useRef<HTMLCanvasElement>(null)
  const issueChartRef = useRef<HTMLCanvasElement>(null)
  const regionChartInstance = useRef<Chart | null>(null)
  const issueChartInstance = useRef<Chart | null>(null)

  useEffect(() => {
    ;(async () => {
      try {
        const response = await api.getDashboardStats()
        if (!response.success) throw new Error('Failed to load stats')
        setStats(response.data)
      } catch (err: any) {
        toast.error('Failed to load dashboard: ' + err.message)
      } finally {
        setLoading(false)
      }
    })()
  }, [])

  /* Charts */
  useEffect(() => {
    if (!stats || !regionChartRef.current || !issueChartRef.current) return

    regionChartInstance.current?.destroy()
    issueChartInstance.current?.destroy()

    // Doughnut - Activities by Region
    const rLabels = Object.keys(stats.charts?.activities_by_region || {})
    const rValues = Object.values(stats.charts?.activities_by_region || {}) as number[]
    const rColors = ['#8b5cf6', '#06b6d4', '#f59e0b', '#10b981', '#f43f5e', '#a855f7']

    regionChartInstance.current = new Chart(regionChartRef.current, {
      type: 'doughnut',
      data: {
        labels: rLabels,
        datasets: [{
          data: rValues,
          backgroundColor: rColors.slice(0, rLabels.length),
          borderWidth: 0,
          hoverOffset: 6,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: '68%',
        plugins: {
          legend: {
            position: 'bottom',
            labels: { padding: 16, usePointStyle: true, font: { size: 11, family: "'Inter', sans-serif" } },
          },
        },
      },
    })

    // Bar - Issues by Status
    const iLabels = Object.keys(stats.charts?.issues_by_status || {})
    const iValues = Object.values(stats.charts?.issues_by_status || {}) as number[]
    const barColors = iLabels.map(s =>
      s === 'Open' ? '#f43f5e' : s === 'In Progress' ? '#f59e0b' : s === 'Closed' ? '#10b981' : '#8b5cf6'
    )

    issueChartInstance.current = new Chart(issueChartRef.current, {
      type: 'bar',
      data: {
        labels: iLabels,
        datasets: [{
          label: 'Issues',
          data: iValues,
          backgroundColor: barColors,
          borderRadius: 6,
          barThickness: 36,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          y: { beginAtZero: true, grid: { color: '#f1f5f9' }, ticks: { font: { size: 11, family: "'Inter', sans-serif" } } },
          x: { grid: { display: false }, ticks: { font: { size: 11, family: "'Inter', sans-serif" } } },
        },
      },
    })

    return () => {
      regionChartInstance.current?.destroy()
      issueChartInstance.current?.destroy()
    }
  }, [stats])

  const kpi = stats?.kpi || {}
  const recent = stats?.recent_activities || []

  /* KPI card definitions matching original dashboard.html exactly */
  const kpiCards = [
    { label: 'Total Activities', value: (kpi.total_activities || 0).toLocaleString(), icon: ListChecks, iconBg: '#f5f3ff', iconColor: '#7c3aed', trendIcon: ArrowUp, trendText: 'Active records', trendVariant: 'up' as const },
    { label: 'In Transition', value: (kpi.total_transitions || 0).toLocaleString(), icon: ArrowLeftRight, iconBg: '#fffbeb', iconColor: '#d97706', trendIcon: Clock, trendText: 'Pending handoff', trendVariant: 'amber' as const },
    { label: 'Open Issues', value: (kpi.open_issues || 0).toLocaleString(), icon: AlertCircle, iconBg: '#fff1f2', iconColor: '#f43f5e', trendIcon: ArrowDown, trendText: 'Needs attention', trendVariant: 'down' as const },
    { label: 'Total Sites', value: (kpi.total_sites || 0).toLocaleString(), icon: Building2, iconBg: '#ecfdf5', iconColor: '#059669', trendIcon: Building2, trendText: 'Across regions', trendVariant: 'up' as const },
  ]

  /* Loading spinner */
  if (loading) {
    return (
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '60vh' }}>
        <Loader2 size={28} style={{ animation: 'spin 1s linear infinite', color: '#7c3aed' }} />
        <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
      </div>
    )
  }

  return (
    <div>
      {/* KPI Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16, marginBottom: 24 }}>
        {kpiCards.map(({ label, value, icon: Icon, iconBg, iconColor, trendIcon, trendText, trendVariant }) => (
          <div
            key={label}
            style={{
              background: '#fff',
              border: '1px solid #e2e8f0',
              borderRadius: '0.75rem',
              padding: 20,
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'flex-start',
              position: 'relative',
              overflow: 'hidden',
              transition: 'all 0.2s cubic-bezier(0.4, 0, 0.2, 1)',
              cursor: 'default',
            }}
            onMouseEnter={e => {
              const el = e.currentTarget
              el.style.boxShadow = '0 4px 6px -1px rgb(0 0 0/0.1), 0 2px 4px -2px rgb(0 0 0/0.1)'
              el.style.borderColor = '#cbd5e1'
              el.style.transform = 'translateY(-2px)'
            }}
            onMouseLeave={e => {
              const el = e.currentTarget
              el.style.boxShadow = 'none'
              el.style.borderColor = '#e2e8f0'
              el.style.transform = 'translateY(0)'
            }}
          >
            <div>
              <div style={{ fontSize: '0.75rem', color: '#64748b', fontWeight: 500, marginBottom: 2 }}>{label}</div>
              <div style={{ fontSize: '1.75rem', fontWeight: 700, color: '#0f172a', letterSpacing: '-0.03em', lineHeight: 1, marginBottom: 4 }}>{value}</div>
              <StatTrend icon={trendIcon} text={trendText} variant={trendVariant} />
            </div>
            <div style={{
              width: 42, height: 42, borderRadius: '0.5rem',
              background: iconBg, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0,
            }}>
              <Icon size={18} color={iconColor} />
            </div>
          </div>
        ))}
      </div>

      {/* Charts Row */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 16, marginBottom: 24 }}>
        {/* Activities by Region */}
        <div 
          style={{ 
            background: '#fff', 
            border: '1px solid #e2e8f0', 
            borderRadius: '0.75rem', 
            overflow: 'hidden', 
            transition: 'all 0.2s cubic-bezier(0.4, 0, 0.2, 1)',
            cursor: 'default',
          }}
          onMouseEnter={e => {
            e.currentTarget.style.boxShadow = '0 4px 6px -1px rgb(0 0 0/0.1), 0 2px 4px -2px rgb(0 0 0/0.1)'
            e.currentTarget.style.borderColor = '#cbd5e1'
          }}
          onMouseLeave={e => {
            e.currentTarget.style.boxShadow = 'none'
            e.currentTarget.style.borderColor = '#e2e8f0'
          }}
        >
          <div style={{
            padding: '16px 20px', borderBottom: '1px solid #f1f5f9',
            display: 'flex', justifyContent: 'space-between', alignItems: 'center',
            background: '#f8fafc',
          }}>
            <h3 style={{ fontSize: '0.875rem', fontWeight: 600, color: '#0f172a', margin: 0, display: 'flex', alignItems: 'center', gap: 8 }}>
              <PieChart size={14} color="#8b5cf6" />
              Activities by Region
            </h3>
          </div>
          <div style={{ padding: 20 }}>
            <div style={{ height: 260 }}>
              <canvas ref={regionChartRef} />
            </div>
          </div>
        </div>

        {/* Issues by Status */}
        <div 
          style={{ 
            background: '#fff', 
            border: '1px solid #e2e8f0', 
            borderRadius: '0.75rem', 
            overflow: 'hidden', 
            transition: 'all 0.2s cubic-bezier(0.4, 0, 0.2, 1)',
            cursor: 'default',
          }}
          onMouseEnter={e => {
            e.currentTarget.style.boxShadow = '0 4px 6px -1px rgb(0 0 0/0.1), 0 2px 4px -2px rgb(0 0 0/0.1)'
            e.currentTarget.style.borderColor = '#cbd5e1'
          }}
          onMouseLeave={e => {
            e.currentTarget.style.boxShadow = 'none'
            e.currentTarget.style.borderColor = '#e2e8f0'
          }}
        >
          <div style={{
            padding: '16px 20px', borderBottom: '1px solid #f1f5f9',
            display: 'flex', justifyContent: 'space-between', alignItems: 'center',
            background: '#f8fafc',
          }}>
            <h3 style={{ fontSize: '0.875rem', fontWeight: 600, color: '#0f172a', margin: 0, display: 'flex', alignItems: 'center', gap: 8 }}>
              <BarChart3 size={14} color="#8b5cf6" />
              Issues by Status
            </h3>
          </div>
          <div style={{ padding: 20 }}>
            <div style={{ height: 260 }}>
              <canvas ref={issueChartRef} />
            </div>
          </div>
        </div>
      </div>

      {/* Recent Activities Table */}
      <div 
        style={{ 
          background: '#fff', 
          border: '1px solid #e2e8f0', 
          borderRadius: '0.75rem', 
          overflow: 'hidden', 
          transition: 'all 0.2s cubic-bezier(0.4, 0, 0.2, 1)',
          cursor: 'default',
        }}
        onMouseEnter={e => {
          e.currentTarget.style.boxShadow = '0 4px 6px -1px rgb(0 0 0/0.1), 0 2px 4px -2px rgb(0 0 0/0.1)'
          e.currentTarget.style.borderColor = '#cbd5e1'
        }}
        onMouseLeave={e => {
          e.currentTarget.style.boxShadow = 'none'
          e.currentTarget.style.borderColor = '#e2e8f0'
        }}
      >
        {/* Card header */}
        <div style={{
          padding: '16px 20px', borderBottom: '1px solid #f1f5f9',
          display: 'flex', justifyContent: 'space-between', alignItems: 'center',
          background: '#f8fafc',
        }}>
          <h3 style={{ fontSize: '0.875rem', fontWeight: 600, color: '#0f172a', margin: 0, display: 'flex', alignItems: 'center', gap: 8 }}>
            <Clock3 size={14} color="#8b5cf6" />
            Recent Activities
          </h3>
          <Link
            to="/activities"
            style={{
              display: 'inline-flex', alignItems: 'center', gap: 6,
              padding: '6px 12px', borderRadius: '0.5rem',
              fontSize: '0.813rem', fontWeight: 500,
              color: '#475569', textDecoration: 'none',
              background: 'transparent',
              transition: 'all 0.15s ease',
            }}
            onMouseEnter={e => { e.currentTarget.style.background = '#f1f5f9' }}
            onMouseLeave={e => { e.currentTarget.style.background = 'transparent' }}
          >
            View All <ArrowRight size={12} />
          </Link>
        </div>

        {/* Table body with cc-table styling */}
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr>
              {['Activity ID', 'Activity Name', 'Site', 'Owner', 'Status'].map(h => (
                <th key={h} style={{
                  background: '#f8fafc',
                  color: '#475569',
                  fontWeight: 600,
                  fontSize: '0.688rem',
                  textTransform: 'uppercase' as const,
                  letterSpacing: '0.05em',
                  padding: '12px 16px',
                  borderBottom: '1px solid #e2e8f0',
                  textAlign: 'left' as const,
                  whiteSpace: 'nowrap' as const,
                }}>
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {recent.length === 0 ? (
              <tr>
                <td colSpan={5} style={{ padding: 40, textAlign: 'center', color: '#94a3b8' }}>
                  <div style={{ display: 'flex', flexDirection: 'column' as const, alignItems: 'center', gap: 8 }}>
                    <Inbox size={32} color="#cbd5e1" />
                    <span style={{ fontSize: '0.875rem', fontWeight: 500 }}>No recent activities</span>
                  </div>
                </td>
              </tr>
            ) : (
              recent.map((a: any, i: number) => (
                <tr
                  key={i}
                  style={{ transition: 'background 0.1s' }}
                  onMouseEnter={e => { e.currentTarget.style.background = '#f8fafc' }}
                  onMouseLeave={e => { e.currentTarget.style.background = 'transparent' }}
                >
                  <td style={{
                    padding: '10px 16px', fontSize: '0.813rem',
                    borderBottom: i === recent.length - 1 ? 'none' : '1px solid #f1f5f9',
                    fontWeight: 600, color: '#7c3aed', verticalAlign: 'middle',
                  }}>
                    {a.line_number || a.id}
                  </td>
                  <td style={{
                    padding: '10px 16px', fontSize: '0.813rem', color: '#334155',
                    borderBottom: i === recent.length - 1 ? 'none' : '1px solid #f1f5f9',
                    verticalAlign: 'middle',
                  }}>
                    {a.activity_type || '-'}
                  </td>
                  <td style={{
                    padding: '10px 16px', fontSize: '0.813rem', color: '#475569',
                    borderBottom: i === recent.length - 1 ? 'none' : '1px solid #f1f5f9',
                    verticalAlign: 'middle',
                  }}>
                    {a.site_name || '-'}
                  </td>
                  <td style={{
                    padding: '10px 16px', fontSize: '0.813rem', color: '#475569',
                    borderBottom: i === recent.length - 1 ? 'none' : '1px solid #f1f5f9',
                    verticalAlign: 'middle',
                  }}>
                    {a.first_owner || '-'}
                  </td>
                  <td style={{
                    padding: '10px 16px', fontSize: '0.813rem',
                    borderBottom: i === recent.length - 1 ? 'none' : '1px solid #f1f5f9',
                    verticalAlign: 'middle',
                  }}>
                    <StatusBadge status={a.status} />
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
