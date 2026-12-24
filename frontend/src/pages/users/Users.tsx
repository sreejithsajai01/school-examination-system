import { useMemo, useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Plus, Search, UserCog, UserCheck, UserX } from 'lucide-react'
import { userService } from '../../services/userService'
import { useAuth } from '../../contexts/AuthContext'
import { PageLoader, EmptyState, ErrorMessage } from '../../components/common/Loader'
import Modal from '../../components/common/Modal'
import type { User } from '../../types'

const createSchema = z.object({
  username: z.string().min(1, 'Username is required'),
  email: z.string().email('Enter a valid email address'),
  password: z.string().min(6, 'Password must be at least 6 characters'),
  first_name: z.string().optional(),
  last_name: z.string().optional(),
  role: z.enum(['ADMIN', 'TEACHER', 'EXAM_CONTROLLER', 'PRINCIPAL']),
})
type CreateForm = z.infer<typeof createSchema>

const ROLE_COLORS: Record<string, string> = {
  ADMIN: 'badge-blue',
  TEACHER: 'badge-green',
  EXAM_CONTROLLER: 'badge-yellow',
  PRINCIPAL: 'badge-gray',
}

export default function Users() {
  const qc = useQueryClient()
  const { user: currentUser } = useAuth()
  const [search, setSearch] = useState('')
  const [showCreate, setShowCreate] = useState(false)
  const [apiError, setApiError] = useState('')

  const { data: users, isLoading, error } = useQuery({
    queryKey: ['users'],
    queryFn: () => userService.list(),
  })

  const { register, handleSubmit, reset, formState: { errors } } = useForm<CreateForm>({
    resolver: zodResolver(createSchema),
    defaultValues: { role: 'TEACHER' },
  })

  const createMut = useMutation({
    mutationFn: (d: CreateForm) => userService.create(d),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['users'] })
      setShowCreate(false)
      setApiError('')
      reset({ username: '', email: '', password: '', first_name: '', last_name: '', role: 'TEACHER' })
    },
    onError: () => setApiError('Failed to create user. Username or email may already exist.'),
  })

  const toggleMut = useMutation({
    mutationFn: (u: User) => userService.update(u.id, { is_active: !u.is_active }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['users'] }),
  })

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase()
    if (!q) return users ?? []
    return (users ?? []).filter(u =>
      [u.username, u.full_name, u.email, u.role].some(v => v?.toLowerCase().includes(q))
    )
  }, [users, search])

  if (isLoading) return <PageLoader />
  if (error) return <ErrorMessage message="Failed to load users." />

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <h2 className="text-lg font-semibold text-gray-900">Users &amp; Teachers ({users?.length ?? 0})</h2>
        <button onClick={() => setShowCreate(true)} className="btn-primary flex items-center justify-center gap-2 self-start sm:self-auto">
          <Plus className="w-4 h-4" /> Add User
        </button>
      </div>

      <div className="card">
        <div className="p-4 border-b border-gray-100">
          <div className="relative max-w-sm w-full">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input
              type="text"
              value={search}
              onChange={e => setSearch(e.target.value)}
              placeholder="Search users by name, email or role…"
              className="input-field pl-9"
            />
          </div>
        </div>

        {!filtered.length ? (
          <EmptyState title="No users found" description="Add a teacher or staff account." icon={UserCog} />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[860px]">
              <thead>
                <tr>
                  <th className="table-header">Username</th>
                  <th className="table-header">Full Name</th>
                  <th className="table-header">Email</th>
                  <th className="table-header">Role</th>
                  <th className="table-header">Status</th>
                  <th className="table-header">Actions</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map(u => (
                  <tr key={u.id} className="hover:bg-gray-50">
                    <td className="table-cell font-medium">{u.username}</td>
                    <td className="table-cell">{u.full_name}</td>
                    <td className="table-cell text-gray-500">{u.email}</td>
                    <td className="table-cell">
                      <span className={ROLE_COLORS[u.role] ?? 'badge-gray'}>{u.role.replace('_', ' ')}</span>
                    </td>
                    <td className="table-cell">
                      <span className={u.is_active ? 'badge-green' : 'badge-gray'}>
                        {u.is_active ? 'ACTIVE' : 'INACTIVE'}
                      </span>
                    </td>
                    <td className="table-cell">
                      <button
                        onClick={() => toggleMut.mutate(u)}
                        disabled={toggleMut.isPending || u.id === currentUser?.id}
                        title={u.id === currentUser?.id ? 'You cannot deactivate yourself' : undefined}
                        className="inline-flex items-center gap-1.5 text-xs font-medium text-gray-600 hover:text-gray-900 disabled:opacity-40 whitespace-nowrap"
                      >
                        {u.is_active ? <UserX className="w-4 h-4" /> : <UserCheck className="w-4 h-4" />}
                        {u.is_active ? 'Deactivate' : 'Activate'}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <Modal open={showCreate} onClose={() => { setShowCreate(false); setApiError('') }} title="Add User / Teacher">
        <form onSubmit={handleSubmit(d => createMut.mutate(d))} className="space-y-4">
          {apiError && (
            <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">{apiError}</div>
          )}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Username</label>
              <input {...register('username')} className="input-field" />
              {errors.username && <p className="mt-1 text-xs text-red-600">{errors.username.message}</p>}
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
              <input type="email" {...register('email')} className="input-field" />
              {errors.email && <p className="mt-1 text-xs text-red-600">{errors.email.message}</p>}
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">First Name</label>
              <input {...register('first_name')} className="input-field" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Last Name</label>
              <input {...register('last_name')} className="input-field" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Role</label>
              <select {...register('role')} className="input-field">
                <option value="TEACHER">Teacher</option>
                <option value="ADMIN">Admin</option>
                <option value="EXAM_CONTROLLER">Exam Controller</option>
                <option value="PRINCIPAL">Principal</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Password</label>
              <input type="password" {...register('password')} className="input-field" />
              {errors.password && <p className="mt-1 text-xs text-red-600">{errors.password.message}</p>}
            </div>
          </div>
          <div className="flex flex-col-reverse sm:flex-row sm:justify-end gap-3">
            <button type="button" onClick={() => setShowCreate(false)} className="btn-secondary">Cancel</button>
            <button type="submit" disabled={createMut.isPending} className="btn-primary">
              {createMut.isPending ? 'Creating…' : 'Create User'}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
