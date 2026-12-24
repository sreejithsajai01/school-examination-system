import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useMutation } from '@tanstack/react-query'
import { studentService } from '../../services/studentService'
import type { Student } from '../../types'

const schema = z.object({
  admission_number: z.string().min(1),
  first_name: z.string().min(1),
  last_name: z.string().min(1),
  date_of_birth: z.string().min(1),
  gender: z.enum(['MALE','FEMALE','OTHER']),
  guardian_name: z.string().min(1),
  guardian_contact: z.string().min(1),
  status: z.enum(['ACTIVE','INACTIVE','TRANSFERRED']).default('ACTIVE'),
})
type FormData = z.infer<typeof schema>

interface Props {
  student?: Student
  onSuccess: () => void
  onCancel: () => void
}

export default function StudentForm({ student, onSuccess, onCancel }: Props) {
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<FormData>({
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
    } : { status: 'ACTIVE' },
  })

  const mut = useMutation({
    mutationFn: (d: FormData) =>
      student ? studentService.update(student.id, d) : studentService.create(d),
    onSuccess,
  })

  const Field = ({ label, name, type = 'text', children }: {
    label: string; name: keyof FormData; type?: string; children?: React.ReactNode
  }) => (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
      {children ?? (
        <input type={type} {...register(name)} className="input-field" />
      )}
      {errors[name] && <p className="mt-1 text-xs text-red-600">{String(errors[name]?.message)}</p>}
    </div>
  )

  return (
    <form onSubmit={handleSubmit(d => mut.mutate(d))} className="space-y-4">
      {mut.isError && (
        <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
          Failed to save student. Check the data and try again.
        </div>
      )}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <Field label="Admission Number" name="admission_number" />
        <Field label="Date of Birth" name="date_of_birth" type="date" />
        <Field label="First Name" name="first_name" />
        <Field label="Last Name" name="last_name" />
        <Field label="Gender" name="gender">
          <select {...register('gender')} className="input-field">
            <option value="MALE">Male</option>
            <option value="FEMALE">Female</option>
            <option value="OTHER">Other</option>
          </select>
        </Field>
        <Field label="Status" name="status">
          <select {...register('status')} className="input-field">
            <option value="ACTIVE">Active</option>
            <option value="INACTIVE">Inactive</option>
            <option value="TRANSFERRED">Transferred</option>
          </select>
        </Field>
        <Field label="Guardian Name" name="guardian_name" />
        <Field label="Guardian Contact" name="guardian_contact" />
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
