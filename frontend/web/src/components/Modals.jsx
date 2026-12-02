import { X, Upload, Trash2, FileText, CheckCircle2, AlertTriangle } from 'lucide-react'
import { useRef } from 'react'

export function ModalShell({ title, onClose, children }) {
  return (
    <div
      onClick={onClose}
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-[#1d1a18]/25 backdrop-blur-sm animate-fade-up"
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="w-full max-w-[460px] rounded-3xl p-6
          bg-[#faf9f5]/95 backdrop-blur-2xl border border-white
          shadow-[0_24px_64px_rgba(29,26,24,0.18)]"
      >
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-[17px] font-bold text-[#1d1a18] m-0">{title}</h2>
          <button
            onClick={onClose}
            className="w-8 h-8 rounded-full flex items-center justify-center hover:bg-[#1d1a18]/8 text-[#6e6760] cursor-pointer"
          >
            <X size={17} />
          </button>
        </div>
        {children}
      </div>
    </div>
  )
}

export function KnowledgeBaseModal({ docs, onUpload, onDelete, uploading, onClose }) {
  const inputRef = useRef(null)

  return (
    <ModalShell title="Knowledge Base" onClose={onClose}>
      <p className="text-[13px] text-[#6e6760] mb-4">
        PDFs are chunked, embedded with Gemini, and stored persistently in ChromaDB.
      </p>

      <input
        ref={inputRef}
        type="file"
        accept=".pdf,application/pdf"
        multiple
        className="hidden"
        onChange={(e) => {
          const files = Array.from(e.target.files || [])
          if (files.length) onUpload(files)
          e.target.value = ''
        }}
      />

      <button
        onClick={() => inputRef.current?.click()}
        disabled={uploading}
        className="w-full py-3.5 px-4 rounded-2xl border-2 border-dashed border-[#ff4a1c]/35
          bg-white/80 hover:bg-white hover:border-[#ff4a1c] transition-all
          flex items-center justify-center gap-2 text-[13.5px] font-semibold text-[#1d1a18] cursor-pointer"
      >
        <Upload size={17} className="text-[#ff4a1c]" />
        <span>{uploading ? 'Indexing PDF…' : 'Upload & Index PDF'}</span>
      </button>

      <div className="mt-5">
        <div className="text-[11px] font-bold uppercase tracking-[0.09em] text-[#6e6760] mb-2">
          Indexed Documents ({docs.length})
        </div>
        {docs.length === 0 ? (
          <p className="text-[13px] text-[#8d857d]">No PDFs indexed yet.</p>
        ) : (
          <div className="flex flex-col gap-2 max-h-[240px] overflow-y-auto">
            {docs.map((doc) => (
              <div
                key={doc.source}
                className="flex items-center justify-between px-3 py-2.5 rounded-xl bg-white border border-[#1d1a18]/6"
              >
                <div className="flex items-center gap-2.5 min-w-0">
                  <FileText size={15} className="text-[#ff4a1c] shrink-0" />
                  <span className="text-[13px] font-medium text-[#1d1a18] truncate">
                    {doc.source}
                  </span>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <span className="font-mono-code text-[11px] px-2 py-0.5 rounded-full bg-[#ff4a1c]/10 text-[#c2330c]">
                    {doc.chunks} ch
                  </span>
                  <button
                    onClick={() => onDelete(doc.source)}
                    className="p-1.5 rounded-lg hover:bg-[#ff4a1c]/12 text-[#6e6760] hover:text-[#c2330c] cursor-pointer"
                  >
                    <Trash2 size={14} />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </ModalShell>
  )
}

export function StatusModal({ apiOnline, docs, chatCount, onClose }) {
  const totalChunks = docs.reduce((sum, d) => sum + (d.chunks || 0), 0)

  return (
    <ModalShell title="System Status" onClose={onClose}>
      <div
        className={`flex items-center gap-2.5 p-3.5 rounded-2xl mb-4 border ${
          apiOnline
            ? 'bg-emerald-50/80 border-emerald-200 text-emerald-900'
            : 'bg-amber-50/80 border-amber-200 text-amber-900'
        }`}
      >
        {apiOnline ? <CheckCircle2 size={18} /> : <AlertTriangle size={18} />}
        <div className="text-[13.5px] font-semibold">
          {apiOnline ? 'FastAPI Backend Online (127.0.0.1:8000)' : 'FastAPI Backend Offline'}
        </div>
      </div>

      <div className="grid grid-cols-3 gap-2.5">
        <div className="p-3 rounded-2xl bg-white border border-[#1d1a18]/6 text-center">
          <div className="text-[11px] uppercase tracking-wider text-[#6e6760]">PDFs</div>
          <div className="text-[20px] font-bold text-[#1d1a18] mt-0.5">{docs.length}</div>
        </div>
        <div className="p-3 rounded-2xl bg-white border border-[#1d1a18]/6 text-center">
          <div className="text-[11px] uppercase tracking-wider text-[#6e6760]">Chunks</div>
          <div className="text-[20px] font-bold text-[#1d1a18] mt-0.5">{totalChunks}</div>
        </div>
        <div className="p-3 rounded-2xl bg-white border border-[#1d1a18]/6 text-center">
          <div className="text-[11px] uppercase tracking-wider text-[#6e6760]">Chats</div>
          <div className="text-[20px] font-bold text-[#1d1a18] mt-0.5">{chatCount}</div>
        </div>
      </div>
    </ModalShell>
  )
}
