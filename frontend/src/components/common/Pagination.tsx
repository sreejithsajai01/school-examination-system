import { ChevronLeft, ChevronRight } from 'lucide-react'

interface Props {
  count: number
  page: number
  pageSize: number
  onPage: (p: number) => void
}

export default function Pagination({ count, page, pageSize, onPage }: Props) {
  const total = Math.ceil(count / pageSize)
  if (total <= 1) return null
  return (
    <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 px-4 py-3 border-t border-gray-100">
      <p className="text-xs sm:text-sm text-gray-500">
        {(page - 1) * pageSize + 1}–{Math.min(page * pageSize, count)} of {count}
      </p>
      <div className="flex flex-wrap items-center gap-1">
        <button
          onClick={() => onPage(page - 1)}
          disabled={page === 1}
          className="p-1.5 rounded hover:bg-gray-100 disabled:opacity-40"
        >
          <ChevronLeft className="w-4 h-4" />
        </button>
        {Array.from({ length: Math.min(total, 7) }, (_, i) => {
          const p = i + 1
          return (
            <button
              key={p}
              onClick={() => onPage(p)}
              className={`w-8 h-8 rounded text-sm font-medium ${
                p === page ? 'bg-blue-600 text-white' : 'hover:bg-gray-100 text-gray-700'
              }`}
            >
              {p}
            </button>
          )
        })}
        <button
          onClick={() => onPage(page + 1)}
          disabled={page === total}
          className="p-1.5 rounded hover:bg-gray-100 disabled:opacity-40"
        >
          <ChevronRight className="w-4 h-4" />
        </button>
      </div>
    </div>
  )
}
