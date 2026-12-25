import { useEffect, useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus, Award, ChevronDown } from 'lucide-react'
import { gradingService } from '../../services/gradingService'
import { PageLoader, EmptyState } from '../../components/common/Loader'
import Modal from '../../components/common/Modal'
import { useForm } from 'react-hook-form'

export default function GradingCriteria() {
  const qc = useQueryClient()
  const [showScheme, setShowScheme] = useState(false)
  const [selectedScheme, setSelectedScheme] = useState<string>('')
  const [selectedVersion, setSelectedVersion] = useState<string>('')
  const [showVersion, setShowVersion] = useState(false)
  const [showRange, setShowRange] = useState(false)
  const [passingPercentage, setPassingPercentage] = useState('35.00')
  const [requireAllSubjectsPass, setRequireAllSubjectsPass] = useState(true)

  const { data: schemes, isLoading } = useQuery({ queryKey: ['grading-schemes'], queryFn: () => gradingService.listSchemes() })
  const { data: versions } = useQuery({
    queryKey: ['grading-versions', selectedScheme],
    queryFn: () => gradingService.listVersions(selectedScheme),
    enabled: !!selectedScheme,
  })
  const { data: ranges } = useQuery({
    queryKey: ['grade-ranges', selectedVersion],
    queryFn: () => gradingService.listRanges(selectedVersion),
    enabled: !!selectedVersion,
  })

  const { register: rs, handleSubmit: hs, reset: rrs } = useForm<{ name: string; description: string }>()
  const { register: rv, handleSubmit: hv, reset: rrv } = useForm<{ version_number: number; status: 'DRAFT' | 'ACTIVE' | 'ARCHIVED' }>()
  const { register: rr, handleSubmit: hr, reset: rrr } = useForm<{ minimum_percentage: string; maximum_percentage: string; grade: string; description: string }>()

  const selectedVersionData = versions?.find(v => v.id === selectedVersion)
  useEffect(() => {
    if (selectedVersionData) {
      setPassingPercentage(selectedVersionData.passing_percentage)
      setRequireAllSubjectsPass(selectedVersionData.require_all_subjects_pass)
    }
  }, [selectedVersionData])

  const schemeMut = useMutation({
    mutationFn: (d: { name: string; description: string }) => gradingService.createScheme(d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['grading-schemes'] }); setShowScheme(false); rrs() },
  })
  const versionMut = useMutation({
    mutationFn: (d: { version_number: number; status: 'DRAFT' | 'ACTIVE' | 'ARCHIVED' }) =>
      gradingService.createVersion(selectedScheme, { ...d, grading_scheme: selectedScheme }),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['grading-versions', selectedScheme] }); setShowVersion(false); rrv() },
  })
  const rangeMut = useMutation({
    mutationFn: (d: { minimum_percentage: string; maximum_percentage: string; grade: string; description: string }) =>
      gradingService.createRange(selectedVersion, { ...d, grading_version: selectedVersion }),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['grade-ranges', selectedVersion] }); setShowRange(false); rrr() },
  })
  const criteriaMut = useMutation({
    mutationFn: () => gradingService.updateVersion(selectedVersion, {
      passing_percentage: passingPercentage,
      require_all_subjects_pass: requireAllSubjectsPass,
    }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['grading-versions', selectedScheme] }),
  })

  const parsedPassing = Number(passingPercentage)
  const passingValid = passingPercentage.trim() !== '' && !Number.isNaN(parsedPassing) && parsedPassing >= 0 && parsedPassing <= 100

  if (isLoading) return <PageLoader />

  return (
    <div className="space-y-5">
      {/* Schemes */}
      <div className="card">
        <div className="px-4 sm:px-5 py-4 border-b border-gray-100 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <h2 className="font-semibold text-gray-900">Grading Schemes</h2>
          <button onClick={() => setShowScheme(true)} className="btn-primary flex items-center gap-2 whitespace-nowrap self-start sm:self-auto">
            <Plus className="w-4 h-4" /> New Scheme
          </button>
        </div>
        {!schemes?.results?.length ? (
          <EmptyState title="No grading schemes" description="Create a grading scheme to get started." icon={Award} />
        ) : (
          <div className="divide-y divide-gray-100">
            {schemes.results.map(s => (
              <div
                key={s.id}
                className={`px-4 sm:px-5 py-3 flex items-center justify-between gap-3 cursor-pointer hover:bg-gray-50 ${selectedScheme === s.id ? 'bg-blue-50' : ''}`}
                onClick={() => { setSelectedScheme(s.id); setSelectedVersion('') }}
              >
                <div>
                  <p className="font-medium text-sm text-gray-900">{s.name}</p>
                  <p className="text-xs text-gray-500">{s.description}</p>
                </div>
                <ChevronDown className={`w-4 h-4 text-gray-400 transition-transform ${selectedScheme === s.id ? 'rotate-180' : ''}`} />
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Versions */}
      {selectedScheme && (
        <div className="card">
          <div className="px-4 sm:px-5 py-4 border-b border-gray-100 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <h2 className="font-semibold text-gray-900">Grading Versions</h2>
            <button onClick={() => setShowVersion(true)} className="btn-primary flex items-center gap-2 whitespace-nowrap self-start sm:self-auto">
              <Plus className="w-4 h-4" /> New Version
            </button>
          </div>
          {!versions?.length ? (
            <EmptyState title="No versions" description="Create a grading version." icon={Award} />
          ) : (
            <div className="divide-y divide-gray-100">
              {versions.map(v => (
                <div
                  key={v.id}
                  className={`px-4 sm:px-5 py-3 flex items-center justify-between gap-3 cursor-pointer hover:bg-gray-50 ${selectedVersion === v.id ? 'bg-blue-50' : ''}`}
                  onClick={() => { setSelectedVersion(v.id); criteriaMut.reset() }}
                >
                  <span className="text-sm font-medium">Version {v.version_number}</span>
                  <span className={v.status === 'ACTIVE' ? 'badge-green' : v.status === 'DRAFT' ? 'badge-yellow' : 'badge-gray'}>{v.status}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Pass / Fail Criteria */}
      {selectedVersion && (
        <div className="card">
          <div className="px-4 sm:px-5 py-4 border-b border-gray-100">
            <h2 className="font-semibold text-gray-900">Pass / Fail Criteria</h2>
            <p className="text-xs text-gray-500 mt-1">
              Configure how overall PASS or FAIL is decided for this grading version.
            </p>
          </div>
          <div className="p-4 sm:p-5 space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Passing Percentage (%)
                </label>
                <input
                  type="number"
                  min="0"
                  max="100"
                  step="0.01"
                  value={passingPercentage}
                  onChange={e => setPassingPercentage(e.target.value)}
                  className="input-field"
                />
                <p className="text-xs text-gray-500 mt-1">
                  Overall percentage below {passingValid ? parsedPassing : '…'}% is marked FAIL.
                  For example, use 35 to fail F grade or 50 to fail below 50%.
                </p>
              </div>
              <label className="flex items-start gap-3 rounded-lg border border-gray-200 p-3 cursor-pointer">
                <input
                  type="checkbox"
                  checked={requireAllSubjectsPass}
                  onChange={e => setRequireAllSubjectsPass(e.target.checked)}
                  className="mt-0.5 h-4 w-4"
                />
                <span>
                  <span className="block text-sm font-medium text-gray-700">
                    Require passing marks in every subject
                  </span>
                  <span className="block text-xs text-gray-500 mt-1">
                    If checked, failing any subject (below its configured passing marks)
                    also marks the overall result FAIL, even when the overall percentage is above the pass mark.
                  </span>
                </span>
              </label>
            </div>
            {!passingValid && (
              <p className="text-sm text-red-600">Passing percentage must be between 0 and 100.</p>
            )}
            {criteriaMut.isError && (
              <p className="text-sm text-red-600">
                Could not save pass/fail criteria. Please check the values and try again.
              </p>
            )}
            <div className="flex flex-wrap items-center gap-3">
              <button
                type="button"
                onClick={() => criteriaMut.mutate()}
                disabled={!passingValid || criteriaMut.isPending}
                className="btn-primary"
              >
                {criteriaMut.isPending ? 'Saving…' : 'Save Criteria'}
              </button>
              {criteriaMut.isSuccess && (
                <span className="text-sm text-green-600">Pass/fail criteria saved.</span>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Grade Ranges */}
      {selectedVersion && (
        <div className="card">
          <div className="px-4 sm:px-5 py-4 border-b border-gray-100 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <h2 className="font-semibold text-gray-900">Grade Ranges</h2>
            <button onClick={() => setShowRange(true)} className="btn-primary flex items-center gap-2 whitespace-nowrap self-start sm:self-auto">
              <Plus className="w-4 h-4" /> Add Range
            </button>
          </div>
          {!ranges?.length ? (
            <EmptyState title="No grade ranges" description="Add grade ranges for this version." icon={Award} />
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full min-w-[520px]">
                <thead><tr>
                  <th className="table-header">Grade</th>
                  <th className="table-header">Min %</th>
                  <th className="table-header">Max %</th>
                  <th className="table-header">Description</th>
                </tr></thead>
                <tbody>
                  {ranges.map(r => (
                    <tr key={r.id} className="hover:bg-gray-50">
                      <td className="table-cell"><span className="badge-blue font-bold">{r.grade}</span></td>
                      <td className="table-cell">{r.minimum_percentage}%</td>
                      <td className="table-cell">{r.maximum_percentage}%</td>
                      <td className="table-cell text-gray-500">{r.description}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* Modals */}
      <Modal open={showScheme} onClose={() => setShowScheme(false)} title="New Grading Scheme">
        <form onSubmit={hs(d => schemeMut.mutate(d))} className="space-y-4">
          <div><label className="block text-sm font-medium text-gray-700 mb-1">Name</label>
            <input {...rs('name', { required: true })} className="input-field" /></div>
          <div><label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
            <textarea {...rs('description')} className="input-field" rows={2} /></div>
          <div className="flex flex-col-reverse sm:flex-row sm:justify-end gap-3">
            <button type="button" onClick={() => setShowScheme(false)} className="btn-secondary">Cancel</button>
            <button type="submit" disabled={schemeMut.isPending} className="btn-primary">Create</button>
          </div>
        </form>
      </Modal>

      <Modal open={showVersion} onClose={() => setShowVersion(false)} title="New Version">
        <form onSubmit={hv(d => versionMut.mutate(d))} className="space-y-4">
          <div><label className="block text-sm font-medium text-gray-700 mb-1">Version Number</label>
            <input type="number" {...rv('version_number', { required: true, valueAsNumber: true })} className="input-field" /></div>
          <div><label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
            <select {...rv('status')} className="input-field">
              <option value="DRAFT">Draft</option>
              <option value="ACTIVE">Active</option>
            </select></div>
          <div className="flex flex-col-reverse sm:flex-row sm:justify-end gap-3">
            <button type="button" onClick={() => setShowVersion(false)} className="btn-secondary">Cancel</button>
            <button type="submit" disabled={versionMut.isPending} className="btn-primary">Create</button>
          </div>
        </form>
      </Modal>

      <Modal open={showRange} onClose={() => setShowRange(false)} title="Add Grade Range">
        <form onSubmit={hr(d => rangeMut.mutate(d))} className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div><label className="block text-sm font-medium text-gray-700 mb-1">Grade</label>
              <input {...rr('grade', { required: true })} className="input-field" placeholder="A+" /></div>
            <div><label className="block text-sm font-medium text-gray-700 mb-1">Min %</label>
              <input type="number" step="0.01" {...rr('minimum_percentage', { required: true })} className="input-field" /></div>
            <div><label className="block text-sm font-medium text-gray-700 mb-1">Max %</label>
              <input type="number" step="0.01" {...rr('maximum_percentage', { required: true })} className="input-field" /></div>
          </div>
          <div><label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
            <input {...rr('description')} className="input-field" placeholder="e.g. Outstanding" /></div>
          <div className="flex flex-col-reverse sm:flex-row sm:justify-end gap-3">
            <button type="button" onClick={() => setShowRange(false)} className="btn-secondary">Cancel</button>
            <button type="submit" disabled={rangeMut.isPending} className="btn-primary">Add</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
