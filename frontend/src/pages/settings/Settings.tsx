import { useEffect, useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { UserCircle, CheckCircle2, AlertCircle } from 'lucide-react'
import { useAuth } from '../../contexts/AuthContext'

const schema = z.object({
  first_name: z.string().max(150, 'Too long'),
  last_name: z.string().max(150, 'Too long'),
  email: z.string().email('Enter a valid email address').or(z.literal('')),
})
type FormData = z.infer<typeof schema>

export default function Settings() {
  const { user, updateProfile } = useAuth()
  const [success, setSuccess] = useState('')
  const [apiError, setApiError] = useState('')

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: { first_name: '', last_name: '', email: '' },
  })

  useEffect(() => {
    if (user) {
      reset({
        first_name: user.first_name ?? '',
        last_name: user.last_name ?? '',
        email: user.email ?? '',
      })
    }
  }, [user, reset])

  const onSubmit = async (data: FormData) => {
    setSuccess('')
    setApiError('')
    try {
      await updateProfile(data)
      setSuccess('Profile updated successfully.')
    } catch (e: unknown) {
      const detail = (e as { response?: { data?: { detail?: string; message?: string } } })
        ?.response?.data
      setApiError(detail?.detail || detail?.message || 'Failed to update profile. Please try again.')
    }
  }

  if (!user) return null

  return (
    <div className="space-y-5 max-w-2xl">
      <div className="card p-4 sm:p-6">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 sm:w-14 sm:h-14 bg-blue-50 rounded-2xl flex items-center justify-center flex-shrink-0">
            <UserCircle className="w-7 h-7 sm:w-8 sm:h-8 text-blue-600" />
          </div>
          <div className="min-w-0">
            <h2 className="text-lg font-bold text-gray-900 break-words">{user.full_name || user.username}</h2>
            <p className="text-sm text-gray-500 break-words">
              {user.username} &nbsp;·&nbsp; <span className="badge-blue">{user.role}</span>
            </p>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="px-5 py-4 border-b border-gray-100">
          <h3 className="font-semibold text-gray-900">Profile Settings</h3>
          <p className="text-xs text-gray-500 mt-0.5">Update your personal information.</p>
        </div>
        <form onSubmit={handleSubmit(onSubmit)} className="p-5 space-y-4">
          {success && (
            <div className="flex items-center gap-2 p-3 bg-green-50 border border-green-200 rounded-lg text-sm text-green-700">
              <CheckCircle2 className="w-4 h-4 flex-shrink-0" />
              {success}
            </div>
          )}
          {apiError && (
            <div className="flex items-center gap-2 p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
              <AlertCircle className="w-4 h-4 flex-shrink-0" />
              {apiError}
            </div>
          )}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Username</label>
              <input value={user.username} disabled className="input-field bg-gray-50 text-gray-500" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Role</label>
              <input value={user.role} disabled className="input-field bg-gray-50 text-gray-500" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">First Name</label>
              <input {...register('first_name')} className="input-field" />
              {errors.first_name && <p className="mt-1 text-xs text-red-600">{errors.first_name.message}</p>}
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Last Name</label>
              <input {...register('last_name')} className="input-field" />
              {errors.last_name && <p className="mt-1 text-xs text-red-600">{errors.last_name.message}</p>}
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
            <input type="email" {...register('email')} className="input-field" />
            {errors.email && <p className="mt-1 text-xs text-red-600">{errors.email.message}</p>}
          </div>

          <div className="flex justify-end pt-2">
            <button type="submit" disabled={isSubmitting} className="btn-primary">
              {isSubmitting ? 'Saving…' : 'Save Changes'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
