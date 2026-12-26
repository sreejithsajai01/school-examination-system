import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus, Calendar, Building2, Layers } from 'lucide-react'
import { academicsService } from '../../services/academicsService'
import { PageLoader, EmptyState, ErrorMessage } from '../../components/common/Loader'
import Modal from '../../components/common/Modal'
import { useForm } from 'react-hook-form'

function AcademicYearsTab() {
  const qc = useQueryClient()
  const [showAdd, setShowAdd] = useState(false)
  const { data, isLoading, error } = useQuery({
    queryKey: ['academic-years'],
    queryFn: () => academicsService.getYears(),
    staleTime: 0,
  })
  const { register, handleSubmit, reset } = useForm<{ name: string; start_date: string; end_date: string }>()
  const mut = useMutation({
    mutationFn: (d: { name: string; start_date: string; end_date: string }) =>
      academicsService.createYear({ ...d, status: 'INACTIVE' }),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['academic-years'] }); setShowAdd(false); reset() },
  })

  if (isLoading) return <PageLoader />
  if (error) return <ErrorMessage message="Failed to load academic years." />

  return (
    <div className="space-y-4">
      <div className="flex justify-end">
        <button onClick={() => setShowAdd(true)} className="btn-primary flex items-center gap-2">
          <Plus className="w-4 h-4" /> Add Year
        </button>
      </div>
      <div className="card">
        {!data?.results?.length ? (
          <EmptyState title="No academic years" description="Create your first academic year." icon={Calendar} />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[560px]">
              <thead><tr>
                <th className="table-header">Name</th>
                <th className="table-header">Start</th>
                <th className="table-header">End</th>
                <th className="table-header">Status</th>
              </tr></thead>
              <tbody>
                {data.results.map(y => (
                  <tr key={y.id} className="hover:bg-gray-50">
                    <td className="table-cell font-medium">{y.name}</td>
                    <td className="table-cell">{y.start_date}</td>
                    <td className="table-cell">{y.end_date}</td>
                    <td className="table-cell">
                      <span className={y.status === 'ACTIVE' ? 'badge-green' : 'badge-gray'}>{y.status}</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
      <Modal open={showAdd} onClose={() => setShowAdd(false)} title="Add Academic Year">
        <form onSubmit={handleSubmit(d => mut.mutate(d))} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Name (e.g. 2024-2025)</label>
            <input {...register('name', { required: true })} className="input-field" placeholder="2024-2025" />
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Start Date</label>
              <input type="date" {...register('start_date', { required: true })} className="input-field" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">End Date</label>
              <input type="date" {...register('end_date', { required: true })} className="input-field" />
            </div>
          </div>
          <div className="flex justify-end gap-3">
            <button type="button" onClick={() => setShowAdd(false)} className="btn-secondary">Cancel</button>
            <button type="submit" disabled={mut.isPending} className="btn-primary">
              {mut.isPending ? 'Creating…' : 'Create'}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  )
}

function ClassesTab() {
  const qc = useQueryClient()
  const [showAdd, setShowAdd] = useState(false)
  const { data, isLoading } = useQuery({
    queryKey: ['classes'],
    queryFn: () => academicsService.getClasses(),
    staleTime: 0,
  })
  const { register, handleSubmit, reset } = useForm<{ name: string }>()
  const mut = useMutation({
    mutationFn: (d: { name: string }) => academicsService.createClass(d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['classes'] }); setShowAdd(false); reset() },
  })

  if (isLoading) return <PageLoader />
  return (
    <div className="space-y-4">
      <div className="flex justify-end">
        <button onClick={() => setShowAdd(true)} className="btn-primary flex items-center gap-2">
          <Plus className="w-4 h-4" /> Add Class
        </button>
      </div>
      <div className="card">
        {!data?.results?.length ? (
          <EmptyState title="No classes" description="Create your first class." icon={Building2} />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[420px]">
              <thead><tr><th className="table-header">Class Name</th><th className="table-header">Created</th></tr></thead>
              <tbody>
                {data.results.map(c => (
                  <tr key={c.id} className="hover:bg-gray-50">
                    <td className="table-cell font-medium">{c.name}</td>
                    <td className="table-cell text-gray-400">{new Date(c.created_at).toLocaleDateString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
      <Modal open={showAdd} onClose={() => setShowAdd(false)} title="Add Class">
        <form onSubmit={handleSubmit(d => mut.mutate(d))} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Class Name</label>
            <input {...register('name', { required: true })} className="input-field" placeholder="e.g. Grade 8" />
          </div>
          <div className="flex justify-end gap-3">
            <button type="button" onClick={() => setShowAdd(false)} className="btn-secondary">Cancel</button>
            <button type="submit" disabled={mut.isPending} className="btn-primary">{mut.isPending ? 'Creating…' : 'Create'}</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}

function SectionsTab() {
  const qc = useQueryClient()
  const [showAdd, setShowAdd] = useState(false)
  const { data, isLoading } = useQuery({
    queryKey: ['sections'],
    queryFn: () => academicsService.getSections(),
    staleTime: 0,
  })
  const { data: classes } = useQuery({
    queryKey: ['classes'],
    queryFn: () => academicsService.getClasses(),
    staleTime: 0,
  })
  const { register, handleSubmit, reset } = useForm<{ academic_class: string; name: string }>()
  const mut = useMutation({
    mutationFn: (d: { academic_class: string; name: string }) => academicsService.createSection(d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['sections'] }); setShowAdd(false); reset() },
  })

  if (isLoading) return <PageLoader />
  return (
    <div className="space-y-4">
      <div className="flex justify-end">
        <button onClick={() => setShowAdd(true)} className="btn-primary flex items-center gap-2">
          <Plus className="w-4 h-4" /> Add Section
        </button>
      </div>
      <div className="card">
        {!data?.results?.length ? (
          <EmptyState title="No sections" description="Create sections for your classes." icon={Layers} />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[420px]">
              <thead><tr>
                <th className="table-header">Class</th>
                <th className="table-header">Section</th>
              </tr></thead>
              <tbody>
                {data.results.map(s => (
                  <tr key={s.id} className="hover:bg-gray-50">
                    <td className="table-cell">{(s as { academic_class_name?: string }).academic_class_name ?? s.academic_class}</td>
                    <td className="table-cell font-medium">{s.name}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
      <Modal open={showAdd} onClose={() => setShowAdd(false)} title="Add Section">
        <form onSubmit={handleSubmit(d => mut.mutate(d))} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Class</label>
            <select {...register('academic_class', { required: true })} className="input-field">
              <option value="">Select class</option>
              {classes?.results?.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Section Name</label>
            <input {...register('name', { required: true })} className="input-field" placeholder="e.g. A" />
          </div>
          <div className="flex justify-end gap-3">
            <button type="button" onClick={() => setShowAdd(false)} className="btn-secondary">Cancel</button>
            <button type="submit" disabled={mut.isPending} className="btn-primary">{mut.isPending ? 'Creating…' : 'Create'}</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}

export default function Academics() {
  const [tab, setTab] = useState<'years' | 'classes' | 'sections'>('years')
  const tabs = [
    { key: 'years', label: 'Academic Years', icon: Calendar },
    { key: 'classes', label: 'Classes', icon: Building2 },
    { key: 'sections', label: 'Sections', icon: Layers },
  ] as const
  return (
    <div className="space-y-4">
      <div className="flex gap-1 bg-white border border-gray-200 rounded-xl p-1 overflow-x-auto max-w-full">
        {tabs.map(({ key, label, icon: Icon }) => (
          <button
            key={key}
            onClick={() => setTab(key)}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors whitespace-nowrap flex-shrink-0 ${
              tab === key ? 'bg-blue-600 text-white' : 'text-gray-600 hover:bg-gray-100'
            }`}
          >
            <Icon className="w-4 h-4" /> {label}
          </button>
        ))}
      </div>
      {tab === 'years' && <AcademicYearsTab />}
      {tab === 'classes' && <ClassesTab />}
      {tab === 'sections' && <SectionsTab />}
    </div>
  )
}
