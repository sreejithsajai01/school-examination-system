import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus, BookOpen } from 'lucide-react'
import { subjectService } from '../../services/examService'
import { academicsService } from '../../services/academicsService'
import { PageLoader, EmptyState } from '../../components/common/Loader'
import Modal from '../../components/common/Modal'
import { useForm } from 'react-hook-form'

export default function Subjects() {
  const qc = useQueryClient()
  const [tab, setTab] = useState<'subjects' | 'assignments'>('subjects')
  const [showAdd, setShowAdd] = useState(false)
  const [showAssign, setShowAssign] = useState(false)

  const { data, isLoading } = useQuery({ queryKey: ['subjects'], queryFn: () => subjectService.list() })
  const { data: classes } = useQuery({ queryKey: ['classes'], queryFn: () => academicsService.getClasses() })
  const { data: classSubjects } = useQuery({ queryKey: ['class-subjects'], queryFn: () => subjectService.classSubjects() })

  const { register: rs, handleSubmit: hs, reset: rrs } = useForm<{ name: string; subject_code: string; description: string }>()
  const { register: ra, handleSubmit: ha, reset: rra } = useForm<{ academic_class: string; subject: string }>()

  const createMut = useMutation({
    mutationFn: (d: { name: string; subject_code: string; description: string }) => subjectService.create(d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['subjects'] }); setShowAdd(false); rrs() },
  })
  const assignMut = useMutation({
    mutationFn: (d: { academic_class: string; subject: string }) => subjectService.assignToClass(d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['class-subjects'] }); setShowAssign(false); rra() },
  })

  if (isLoading) return <PageLoader />

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div className="flex gap-1 bg-white border border-gray-200 rounded-xl p-1 overflow-x-auto max-w-full">
          {(['subjects', 'assignments'] as const).map(t => (
            <button key={t} onClick={() => setTab(t)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors whitespace-nowrap flex-shrink-0 ${tab === t ? 'bg-blue-600 text-white' : 'text-gray-600 hover:bg-gray-100'}`}>
              {t === 'subjects' ? 'Subjects' : 'Class Assignments'}
            </button>
          ))}
        </div>
        <button onClick={() => tab === 'subjects' ? setShowAdd(true) : setShowAssign(true)} className="btn-primary flex items-center justify-center gap-2 whitespace-nowrap self-start sm:self-auto">
          <Plus className="w-4 h-4" /> {tab === 'subjects' ? 'Add Subject' : 'Assign to Class'}
        </button>
      </div>

      {tab === 'subjects' && (
        <div className="card">
          {!data?.results?.length ? <EmptyState title="No subjects" icon={BookOpen} /> : (
            <div className="overflow-x-auto">
              <table className="w-full min-w-[520px]">
                <thead><tr>
                  <th className="table-header">Code</th>
                  <th className="table-header">Name</th>
                  <th className="table-header">Description</th>
                </tr></thead>
                <tbody>
                  {data.results.map(s => (
                    <tr key={s.id} className="hover:bg-gray-50">
                      <td className="table-cell font-mono text-xs">{s.subject_code}</td>
                      <td className="table-cell font-medium">{s.name}</td>
                      <td className="table-cell text-gray-500">{s.description || '—'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {tab === 'assignments' && (
        <div className="card">
          {!classSubjects?.results?.length ? <EmptyState title="No assignments" icon={BookOpen} /> : (
            <div className="overflow-x-auto">
              <table className="w-full min-w-[420px]">
                <thead><tr>
                  <th className="table-header">Class</th>
                  <th className="table-header">Subject</th>
                </tr></thead>
                <tbody>
                  {classSubjects.results.map(cs => (
                    <tr key={cs.id} className="hover:bg-gray-50">
                      <td className="table-cell">{cs.class_name || cs.academic_class}</td>
                      <td className="table-cell font-medium">{cs.subject_name || cs.subject}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      <Modal open={showAdd} onClose={() => setShowAdd(false)} title="Add Subject">
        <form onSubmit={hs(d => createMut.mutate(d))} className="space-y-4">
          <div><label className="block text-sm font-medium text-gray-700 mb-1">Name</label>
            <input {...rs('name', { required: true })} className="input-field" /></div>
          <div><label className="block text-sm font-medium text-gray-700 mb-1">Subject Code</label>
            <input {...rs('subject_code', { required: true })} className="input-field" /></div>
          <div><label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
            <textarea {...rs('description')} className="input-field" rows={2} /></div>
          <div className="flex flex-col-reverse sm:flex-row sm:justify-end gap-3">
            <button type="button" onClick={() => setShowAdd(false)} className="btn-secondary">Cancel</button>
            <button type="submit" disabled={createMut.isPending} className="btn-primary">Create</button>
          </div>
        </form>
      </Modal>

      <Modal open={showAssign} onClose={() => setShowAssign(false)} title="Assign Subject to Class">
        <form onSubmit={ha(d => assignMut.mutate(d))} className="space-y-4">
          <div><label className="block text-sm font-medium text-gray-700 mb-1">Class</label>
            <select {...ra('academic_class', { required: true })} className="input-field">
              <option value="">Select class</option>
              {classes?.results?.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select></div>
          <div><label className="block text-sm font-medium text-gray-700 mb-1">Subject</label>
            <select {...ra('subject', { required: true })} className="input-field">
              <option value="">Select subject</option>
              {data?.results?.map(s => <option key={s.id} value={s.id}>{s.name}</option>)}
            </select></div>
          <div className="flex flex-col-reverse sm:flex-row sm:justify-end gap-3">
            <button type="button" onClick={() => setShowAssign(false)} className="btn-secondary">Cancel</button>
            <button type="submit" disabled={assignMut.isPending} className="btn-primary">Assign</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
