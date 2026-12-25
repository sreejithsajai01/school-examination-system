import type { AxiosError } from 'axios'

export function apiErrorMessage(err: unknown, fallback: string): string {
  const error = err as AxiosError<{ detail?: string; message?: string }>
  const detail = error?.response?.data?.detail || error?.response?.data?.message
  if (detail) return detail
  if (error?.code === 'ECONNABORTED') {
    return 'Request timed out while the server was waking up. Please try again.'
  }
  if (!error?.response) {
    return 'Cannot reach the server. Check your connection and try again.'
  }
  return fallback
}
