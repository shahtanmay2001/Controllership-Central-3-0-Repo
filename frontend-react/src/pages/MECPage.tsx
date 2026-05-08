import { useEffect, useState, useCallback } from 'react'
import { api } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select } from '@/components/ui/select'
import { Loader2, ChevronLeft, ChevronRight } from 'lucide-react'
import { toast } from 'sonner'

function StatusBadge({ status }: { status: string }) {
  const map: Record<string, 'default' | 'success' | 'warning' | 'destructive' | 'secondary'> = {
    Completed: 'success', 'In Progress': 'warning', Pending: 'secondary', 'Not Started': 'secondary',
  }
  return <Badge variant={map[status] ?? 'secondary'}>{status || '-'}</Badge>
}

export default function MECPage() {
  const [items, setItems] = useState<any[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [pageSize] = useState(50)
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [loading, setLoading] = useState(false)

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const params: Record<string, unknown> = {
        page, limit: pageSize,
        ...(search && { search }),
        ...(statusFilter && { status: statusFilter }),
      }
      const res = await api.getMEC(params)
      setItems(res.data?.items || res.items || [])
      setTotal(res.data?.total || res.total || 0)
    } catch (err: any) {
      toast.error('Failed to load MEC data: ' + err.message)
    } finally {
      setLoading(false)
    }
  }, [page, pageSize, search, statusFilter])

  useEffect(() => { load() }, [load])

  const totalPages = Math.ceil(total / pageSize)

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-xl font-semibold text-slate-900">Month End Checklist</h1>
        <p className="text-sm text-slate-500 mt-0.5">Track month-end close activities and status</p>
      </div>

      <Card className="mb-4">
        <CardContent className="p-4">
          <div className="flex gap-4 items-end">
            <div className="flex-1 space-y-1">
              <Label>Search</Label>
              <Input placeholder="Search checklist items..." value={search} onChange={(e) => setSearch(e.target.value)} />
            </div>
            <div className="w-48 space-y-1">
              <Label>Status</Label>
              <Select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
                <option value="">All Statuses</option>
                {['Not Started', 'In Progress', 'Completed', 'Pending'].map((s) => (
                  <option key={s} value={s}>{s}</option>
                ))}
              </Select>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-sm">Checklist Items</CardTitle>
        </CardHeader>
        <CardContent className="p-0">
          {loading ? (
            <div className="flex justify-center items-center py-12"><Loader2 className="h-6 w-6 animate-spin text-violet-600" /></div>
          ) : (
            <>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b bg-slate-50">
                      {['ID', 'Activity', 'Site', 'Owner', 'Period', 'Due Date', 'Status'].map((h) => (
                        <th key={h} className="px-4 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wide">{h}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {items.length === 0 ? (
                      <tr><td colSpan={7} className="px-4 py-12 text-center text-slate-400">No MEC items found</td></tr>
                    ) : items.map((item: any) => (
                      <tr key={item.id} className="border-b last:border-0 hover:bg-slate-50">
                        <td className="px-4 py-2.5 text-xs text-slate-500">{item.id}</td>
                        <td className="px-4 py-2.5 max-w-[200px] truncate text-slate-700">{item.activity_name || item.checklist_item || '-'}</td>
                        <td className="px-4 py-2.5 text-slate-600">{item.site_name || '-'}</td>
                        <td className="px-4 py-2.5 text-slate-600">{item.owner || item.responsible_person || '-'}</td>
                        <td className="px-4 py-2.5 text-slate-600">{item.period || item.month_year || '-'}</td>
                        <td className="px-4 py-2.5 text-xs text-slate-400">
                          {item.due_date ? new Date(item.due_date).toLocaleDateString() : '-'}
                        </td>
                        <td className="px-4 py-2.5"><StatusBadge status={item.status} /></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <div className="flex items-center justify-between px-4 py-3 border-t">
                <span className="text-xs text-slate-500">
                  {total > 0 ? `Showing ${(page - 1) * pageSize + 1}–${Math.min(page * pageSize, total)} of ${total.toLocaleString()}` : 'No results'}
                </span>
                <div className="flex items-center gap-1">
                  <Button size="icon" variant="ghost" className="h-7 w-7" disabled={page <= 1} onClick={() => setPage(p => p - 1)}>
                    <ChevronLeft className="h-4 w-4" />
                  </Button>
                  <span className="text-xs px-2">Page {page} of {totalPages || 1}</span>
                  <Button size="icon" variant="ghost" className="h-7 w-7" disabled={page >= totalPages} onClick={() => setPage(p => p + 1)}>
                    <ChevronRight className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            </>
          )}
        </CardContent>
      </Card>
    </div>
  )
}


