import { useEffect, useRef } from 'react'
import { Controller, useForm } from 'react-hook-form'
import type { FieldErrors, UseFormRegister } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import type { AxiosError } from 'axios'
import { studentService } from '../../services/studentService'
import { academicsService } from '../../services/academicsService'
import type { Student } from '../../types'

const schema = z.object({
  admission_number: z.string().min(1, 'Admission number is required'),
  first_name: z.string().min(1, 'First name is required'),
  last_name: z.string().min(1, 'Last name is required'),
  date_of_birth: z.string().min(1, 'Date of birth is required'),
  gender: z.enum(['MALE','FEMALE','OTHER']),
  guardian_name: z.string().min(1, 'Guardian name is required'),
  guardian_contact: z.string().min(1, 'Guardian contact is required'),
  status: z.enum(['ACTIVE','INACTIVE','TRANSFERRED']).default('ACTIVE'),
  academic_year: z.string().optional(),
  academic_class: z.string().optional(),
  section: z.string().optional(),
}).superRefine((data, ctx) => {
  const selected = [data.academic_year, data.academic_class, data.section].filter(Boolean)
  if (selected.length > 0 && selected.length < 3) {
    if (!data.academic_year) {
      ctx.addIssue({ code: z.ZodIssueCode.custom, path: ['academic_year'], message: 'Select an academic year.' })
    }
    if (!data.academic_class) {
      ctx.addIssue({ code: z.ZodIssueCode.custom, path: ['academic_class'], message: 'Select a class.' })
    }
    if (!data.section) {
      ctx.addIssue({ code: z.ZodIssueCode.custom, path: ['section'], message: 'Select a section.' })
    }
  }
})
type FormData = z.infer<typeof schema>

function apiErrorMessage(err: unknown, fallback: string): string {
  const axiosErr = err as AxiosError<{
    detail?: string
    message?: string
    errors?: Record<string, string[] | string>
  }>
  const data = axiosErr?.response?.data
  if (data?.detail) return data.detail
  if (data?.message) return data.message
  if (data?.errors) {
    const first = Object.values(data.errors)[0]
    if (Array.isArray(first) && first.length) return String(first[0])
    if (typeof first === 'string' && first) return first
  }
  if (err instanceof Error && err.message) return err.message
  return fallback
}

function todayIso(): string {
  const now = new Date()
  const local = new Date(now.getTime() - now.getTimezoneOffset() * 60000)
  return local.toISOString().slice(0, 10)
}

interface Props {
  student?: Student
  onSuccess: () => void
  onCancel: () => void
}

function Field({ label, name, type = 'text', register, errors, children }: {
  label: string
  name: keyof FormData
  type?: string
  register: UseFormRegister<FormData>
  errors: FieldErrors<FormData>
  children?: React.ReactNode
}) {
  const error = errors[name]
  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
      {children ?? (
        <input type={type} {...register(name)} className="input-field" />
      )}
      {error && <p className="mt-1 text-xs text-red-600">{String(error.message)}</p>}
    </div>
  )
}

export default function StudentForm({ student, onSuccess, onCancel }: Props) {
  const qc = useQueryClient()
  const currentEnrollment = student?.current_enrollment ?? null

  const { data: yearsData, error: yearsError } = useQuery({
    queryKey: ['academic-years'],
    queryFn: () => academicsService.getYears(),
    staleTime: 0,
    refetchOnMount: 'always',
  })
  const { data: classesData, error: classesError } = useQuery({
    queryKey: ['classes'],
    queryFn: () => academicsService.getClasses(),
    staleTime: 0,
    refetchOnMount: 'always',
  })
  const { data: sectionsData, error: sectionsError } = useQuery({
    queryKey: ['sections'],
    queryFn: () => academicsService.getSections(),
    staleTime: 0,
    refetchOnMount: 'always',
  })

  const years = yearsData?.results ?? []
  const classes = classesData?.results ?? []
  const sections = sectionsData?.results ?? []
  const lookupError = yearsError || classesError || sectionsError

  const { register, control, handleSubmit, setValue, watch, formState: { errors, isSubmitting } } = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: student ? {
      admission_number: student.admission_number,
      first_name: student.first_name,
      last_name: student.last_name,
      date_of_birth: student.date_of_birth,
      gender: student.gender,
      guardian_name: student.guardian_name,
      guardian_contact: student.guardian_contact,
      status: student.status,
      academic_year: currentEnrollment?.academic_year ?? '',
      academic_class: currentEnrollment?.academic_class ?? '',
      section: currentEnrollment?.section ?? '',
    } : {
      status: 'ACTIVE',
      academic_year: '',
      academic_class: '',
      section: '',
    },
  })

  const selectedClass = watch('academic_class')
  const availableSections = selectedClass
    ? sections.filter(s => s.academic_class === selectedClass)
    : []

  const editingId = student?.id ?? null
  const createdIdRef = useRef<string | null>(editingId)
  useEffect(() => { createdIdRef.current = editingId }, [editingId])

  const mut = useMutation({
    mutationFn: async (d: FormData) => {
      const payload = {
        admission_number: d.admission_number,
        first_name: d.first_name,
        last_name: d.last_name,
        date_of_birth: d.date_of_birth,
        gender: d.gender,
        guardian_name: d.guardian_name,
        guardian_contact: d.guardian_contact,
        status: d.status,
      }

      let saved: Student
      if (createdIdRef.current) {
        saved = await studentService.update(createdIdRef.current, payload)
      } else {
        saved = await studentService.create(payload)
        createdIdRef.current = saved.id
      }

      const year = d.academic_year || ''
      const klass = d.academic_class || ''
      const section = d.section || ''
      if (year && klass && section) {
        const enrollment = saved.current_enrollment ?? null
        if (enrollment) {
          const unchanged = (
            enrollment.academic_year === year &&
            enrollment.academic_class === klass &&
            enrollment.section === section
          )
          if (!unchanged) {
            if (enrollment.academic_year !== year) {
              throw new Error(
                'Changing the academic year of an active enrollment is not supported. Keep the current academic year and change the class or section instead.',
              )
            }
            await studentService.transfer(saved.id, {
              new_class: klass,
              new_section: section,
              academic_year: year,
              transfer_date: todayIso(),
            })
          }
        } else {
          await studentService.enroll(saved.id, {
            academic_year: year,
            academic_class: klass,
            section,
            start_date: todayIso(),
          })
        }
      }
      return saved
    },
    onSuccess: (saved) => {
      qc.invalidateQueries({ queryKey: ['students'] })
      qc.invalidateQueries({ queryKey: ['student', saved.id] })
      qc.invalidateQueries({ queryKey: ['enrollments', saved.id] })
      qc.invalidateQueries({ queryKey: ['section-history', saved.id] })
      onSuccess()
    },
    onError: () => {
      if (createdIdRef.current) {
        qc.invalidateQueries({ queryKey: ['students'] })
      }
    },
  })

  return (
    <form onSubmit={handleSubmit(d => mut.mutate(d))} className="space-y-4">
      {mut.isError && (
        <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
          {apiErrorMessage(mut.error, 'Failed to save student. Check the data and try again.')}
        </div>
      )}
      {lookupError && (
        <div className="p-3 bg-yellow-50 border border-yellow-200 rounded-lg text-sm text-yellow-800">
          Could not refresh academic years, classes, or sections. Reopen this form to try again.
        </div>
      )}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <Field label="Admission Number" name="admission_number" register={register} errors={errors} />
        <Field label="Date of Birth" name="date_of_birth" type="date" register={register} errors={errors} />
        <Field label="First Name" name="first_name" register={register} errors={errors} />
        <Field label="Last Name" name="last_name" register={register} errors={errors} />
        <Field label="Gender" name="gender" register={register} errors={errors}>
          <select {...register('gender')} className="input-field">
            <option value="MALE">Male</option>
            <option value="FEMALE">Female</option>
            <option value="OTHER">Other</option>
          </select>
        </Field>
        <Field label="Status" name="status" register={register} errors={errors}>
          <select {...register('status')} className="input-field">
            <option value="ACTIVE">Active</option>
            <option value="INACTIVE">Inactive</option>
            <option value="TRANSFERRED">Transferred</option>
          </select>
        </Field>
        <Field label="Guardian Name" name="guardian_name" register={register} errors={errors} />
        <Field label="Guardian Contact" name="guardian_contact" register={register} errors={errors} />
      </div>

      <div className="border-t border-gray-100 pt-4 space-y-2">
        <h3 className="text-sm font-semibold text-gray-900">Class &amp; Section Assignment</h3>
        {currentEnrollment ? (
          <p className="text-xs text-gray-500">
            Current: {currentEnrollment.academic_year_name} · {currentEnrollment.class_name} /{' '}
            {currentEnrollment.section_name}. Changing the class or section closes the current
            enrollment and creates a new one. Existing exam marks and enrollment history are preserved.
          </p>
        ) : (
          <p className="text-xs text-gray-500">
            Leave all three blank to save without an enrollment, or select an academic year, class,
            and section to enroll the student.
          </p>
        )}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 pt-1">
          <Field label="Academic Year" name="academic_year" register={register} errors={errors}>
            <Controller
              control={control}
              name="academic_year"
              render={({ field }) => (
                <select
                  name={field.name}
                  ref={field.ref}
                  value={field.value ?? ''}
                  onChange={field.onChange}
                  onBlur={field.onBlur}
                  disabled={!!currentEnrollment}
                  className="input-field disabled:bg-gray-100"
                >
                  <option value="">Select year</option>
                  {years.map(y => (
                    <option key={y.id} value={y.id}>
                      {y.name}{y.status === 'ACTIVE' ? ' (Active)' : ''}
                    </option>
                  ))}
                </select>
              )}
            />
          </Field>
          <Field label="Class" name="academic_class" register={register} errors={errors}>
            <Controller
              control={control}
              name="academic_class"
              render={({ field }) => (
                <select
                  name={field.name}
                  ref={field.ref}
                  value={field.value ?? ''}
                  onChange={e => {
                    field.onChange(e)
                    setValue('section', '', { shouldDirty: true })
                  }}
                  onBlur={field.onBlur}
                  className="input-field"
                >
                  <option value="">Select class</option>
                  {classes.map(c => (
                    <option key={c.id} value={c.id}>{c.name}</option>
                  ))}
                </select>
              )}
            />
          </Field>
          <Field label="Section" name="section" register={register} errors={errors}>
            <Controller
              control={control}
              name="section"
              render={({ field }) => (
                <select
                  name={field.name}
                  ref={field.ref}
                  value={field.value ?? ''}
                  onChange={field.onChange}
                  onBlur={field.onBlur}
                  disabled={!selectedClass}
                  className="input-field disabled:bg-gray-100"
                >
                  <option value="">{selectedClass ? 'Select section' : 'Select class first'}</option>
                  {availableSections.map(s => (
                    <option key={s.id} value={s.id}>{s.name}</option>
                  ))}
                </select>
              )}
            />
          </Field>
        </div>
      </div>

      <div className="flex justify-end gap-3 pt-2">
        <button type="button" onClick={onCancel} className="btn-secondary">Cancel</button>
        <button type="submit" disabled={isSubmitting || mut.isPending} className="btn-primary">
          {mut.isPending ? 'Saving…' : student ? 'Update' : 'Register'}
        </button>
      </div>
    </form>
  )
}
