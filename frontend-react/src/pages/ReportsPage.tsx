import { useRef, useState } from 'react'
import { api } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Loader2, Sparkles, TrendingUp, Search, BarChart2 } from 'lucide-react'
import { toast } from 'sonner'
import { Chart, registerables } from 'chart.js'

Chart.register(...registerables)

const SUGGESTED_PROMPTS = [
  'Show activities by region breakdown',
  'What are the top sites by activity count?',
  'Issues trend over the last 6 months',
  'Activities by status distribution',
  'Work transitions by completion status',
  'Critical vs non-critical activities',
]

export default function ReportsPage() {
  const [prompt, setPrompt] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<any>(null)
  const [history, setHistory] = useState<string[]>([])
  const chartRef = useRef<HTMLCanvasElement>(null)
  const trendChartRef = useRef<HTMLCanvasElement>(null)
  const chartInstance = useRef<Chart | null>(null)
  const trendChartInstance = useRef<Chart | null>(null)

  const runQuery = async (queryPrompt: string) => {
    if (!queryPrompt.trim()) { toast.error('Please enter a question'); return }
    setLoading(true)
    setResult(null)
    try {
      const data = await api.queryAnalytics(queryPrompt)
      setResult(data)
      setHistory((prev) => [queryPrompt, ...prev.filter((h) => h !== queryPrompt)].slice(0, 10))

      // Render main chart
      setTimeout(() => {
        if (chartRef.current && data.chart) {
          chartInstance.current?.destroy()
          chartInstance.current = new Chart(chartRef.current, {
            type: data.chart.type || 'bar',
            data: data.chart.data,
            options: {
              responsive: true,
              maintainAspectRatio: false,
              plugins: {
                legend: { position: 'bottom', labels: { padding: 16, usePointStyle: true, font: { size: 11 } } },
                title: { display: !!data.chart.title, text: data.chart.title, font: { size: 14 } },
              },
              ...(data.chart.type !== 'doughnut' && data.chart.type !== 'pie' ? {
                scales: {
                  y: { beginAtZero: true, grid: { color: '#f1f5f9' }, ticks: { font: { size: 11 } } },
                  x: { grid: { display: false }, ticks: { font: { size: 11 } } },
                },
              } : { cutout: '65%' }),
            },
          })
        }

        // Render trend chart if present
        if (trendChartRef.current && data.trend) {
          trendChartInstance.current?.destroy()
          trendChartInstance.current = new Chart(trendChartRef.current, {
            type: 'line',
            data: data.trend.data,
            options: {
              responsive: true,
              maintainAspectRatio: false,
              plugins: { legend: { display: false } },
              scales: {
                y: { beginAtZero: true, grid: { color: '#f1f5f9' }, ticks: { font: { size: 11 } } },
                x: { grid: { display: false }, ticks: { font: { size: 11 } } },
              },
            },
          })
        }
      }, 100)
    } catch (err: any) {
      toast.error('Analytics query failed: ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      {/* Hero */}
      <div className="relative rounded-2xl overflow-hidden mb-6 p-8 bg-gradient-to-br from-indigo-950 via-indigo-800 to-indigo-600 text-white">
        {/* Decorative blobs */}
        <div className="absolute -top-20 -right-20 w-80 h-80 bg-indigo-500/20 rounded-full blur-3xl" />
        <div className="absolute -bottom-20 left-10 w-60 h-60 bg-cyan-500/15 rounded-full blur-3xl" />

        <div className="relative z-10">
          <div className="flex items-center gap-3 mb-2">
            <h1 className="text-2xl font-bold">AI Analytics</h1>
            <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-gradient-to-r from-cyan-500 to-violet-500 text-white uppercase tracking-wide">AI</span>
          </div>
          <p className="text-indigo-200 text-sm mb-6">Ask natural language questions about your data to generate instant insights and visualizations</p>

          {/* Prompt Input */}
          <div className="flex gap-3">
            <div className="flex-1 relative">
              <Search className="absolute left-4 top-1/2 -translate-y-1/2 h-5 w-5 text-white/40" />
              <input
                type="text"
                className="w-full pl-12 pr-4 py-4 rounded-xl bg-white/10 border-2 border-white/20 text-white placeholder-white/40 text-sm focus:outline-none focus:border-cyan-400 focus:bg-white/15 transition-all"
                placeholder="Ask anything... e.g. Show me activities by region"
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                onKeyDown={(e) => { if (e.key === 'Enter') runQuery(prompt) }}
              />
            </div>
            <button
              onClick={() => runQuery(prompt)}
              disabled={loading}
              className="px-6 py-4 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-500 text-white font-semibold text-sm flex items-center gap-2 whitespace-nowrap hover:shadow-lg hover:shadow-cyan-500/25 transition-all disabled:opacity-60 disabled:cursor-not-allowed"
            >
              {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
              {loading ? 'Analyzing...' : 'Analyze'}
            </button>
          </div>

          {/* Suggestion chips */}
          <div className="flex flex-wrap gap-2 mt-4">
            {SUGGESTED_PROMPTS.map((s) => (
              <button
                key={s}
                onClick={() => { setPrompt(s); runQuery(s) }}
                className="px-3 py-1.5 rounded-full bg-white/10 border border-white/20 text-white/80 text-xs hover:bg-white/20 hover:border-cyan-400 hover:text-white transition-all"
              >
                {s}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Results */}
      {!result && !loading && (
        <Card>
          <CardContent className="py-16 flex flex-col items-center text-center">
            <div className="flex h-20 w-20 items-center justify-center rounded-full bg-gradient-to-br from-indigo-50 to-cyan-50 mb-5">
              <BarChart2 className="h-8 w-8 text-indigo-500" />
            </div>
            <h3 className="text-lg font-semibold text-slate-800 mb-2">Ready to analyze your data</h3>
            <p className="text-sm text-slate-500 max-w-md">
              Type a question or click one of the suggested prompts above to generate instant charts and insights powered by AI.
            </p>
          </CardContent>
        </Card>
      )}

      {loading && (
        <Card>
          <CardContent className="py-16 flex flex-col items-center">
            <Loader2 className="h-8 w-8 animate-spin text-indigo-500 mb-4" />
            <p className="text-sm text-slate-500">Analyzing your data...</p>
          </CardContent>
        </Card>
      )}

      {result && !loading && (
        <div className="space-y-4">
          {/* Query interpretation bar */}
          <div className="flex items-center gap-3 bg-violet-600 border border-violet-300 rounded-xl px-4 py-3">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-indigo-500 to-cyan-500 text-white shrink-0">
              <Sparkles className="h-4 w-4" />
            </div>
            <div>
              <p className="text-xs text-violet-600 font-medium">{result.interpretation || `Showing results for: "${prompt}"`}</p>
              {result.record_count !== undefined && (
                <p className="text-xs text-slate-400">{result.record_count.toLocaleString()} records analyzed</p>
              )}
            </div>
          </div>

          {/* KPI Cards */}
          {result.kpis && result.kpis.length > 0 && (
            <div className="grid gap-4" style={{ gridTemplateColumns: `repeat(${Math.min(result.kpis.length, 4)}, 1fr)` }}>
              {result.kpis.map((kpi: any, i: number) => (
                <Card key={i}>
                  <CardContent className="p-5">
                    <p className="text-xs text-slate-500 uppercase mb-1">{kpi.label}</p>
                    <p className="text-2xl font-bold text-slate-900">{typeof kpi.value === 'number' ? kpi.value.toLocaleString() : kpi.value}</p>
                    {kpi.sub && <p className="text-xs text-slate-400 mt-1">{kpi.sub}</p>}
                  </CardContent>
                </Card>
              ))}
            </div>
          )}

          {/* Main Chart */}
          {result.chart && (
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm flex items-center gap-2">
                  <BarChart2 className="h-4 w-4 text-indigo-500" />
                  {result.chart.title || 'Results Chart'}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div style={{ height: 320 }}>
                  <canvas ref={chartRef} />
                </div>
              </CardContent>
            </Card>
          )}

          {/* Trend Chart */}
          {result.trend && (
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm flex items-center gap-2">
                  <TrendingUp className="h-4 w-4 text-cyan-500" />
                  {result.trend.title || 'Trend Over Time'}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div style={{ height: 280 }}>
                  <canvas ref={trendChartRef} />
                </div>
              </CardContent>
            </Card>
          )}

          {/* Insights */}
          {result.insights && result.insights.length > 0 && (
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm flex items-center gap-2">
                  <Sparkles className="h-4 w-4 text-violet-500" />
                  AI Insights
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ul className="space-y-2">
                  {result.insights.map((insight: string, i: number) => (
                    <li key={i} className="flex items-start gap-2 text-sm text-slate-700 py-2 border-b last:border-0">
                      <span className="mt-2 h-1.5 w-1.5 rounded-full bg-indigo-500 shrink-0" />
                      {insight}
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          )}

          {/* Data Table */}
          {result.table && result.table.rows && result.table.rows.length > 0 && (
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm">{result.table.title || 'Data Table'}</CardTitle>
              </CardHeader>
              <CardContent className="p-0">
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="border-b bg-slate-50">
                        {result.table.columns?.map((col: string) => (
                          <th key={col} className="px-4 py-3 text-left text-xs font-medium text-slate-500 uppercase">{col}</th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {result.table.rows.map((row: any, i: number) => (
                        <tr key={i} className="border-b last:border-0 hover:bg-slate-50">
                          {result.table.columns?.map((col: string) => (
                            <td key={col} className="px-4 py-2.5 text-slate-700">{row[col] ?? '-'}</td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      )}

      {/* History */}
      {history.length > 0 && (
        <div className="mt-8 border-t pt-5">
          <p className="text-xs font-semibold text-slate-400 uppercase mb-3">Recent Queries</p>
          <div className="flex flex-wrap gap-2">
            {history.map((h, i) => (
              <button
                key={i}
                onClick={() => { setPrompt(h); runQuery(h) }}
                className="px-3 py-1.5 text-xs rounded-lg bg-slate-100 text-slate-600 hover:bg-slate-200 transition-colors"
              >
                {h}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}


