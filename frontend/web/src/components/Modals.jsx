import {
  X,
  Upload,
  Trash2,
  FileText,
  CheckCircle2,
  AlertTriangle,
  Clock,
  ArrowUpRight,
} from 'lucide-react'
import { useRef } from 'react'

export function ModalShell({ title, onClose, maxWidth = 'max-w-[460px]', children }) {
  return (
    <div
      onClick={onClose}
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-[#1d1a18]/25 backdrop-blur-sm animate-backdrop"
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className={`w-full ${maxWidth} rounded-3xl p-6
          bg-[#faf9f5]/95 backdrop-blur-2xl border border-white
          shadow-[0_24px_64px_rgba(29,26,24,0.18)] animate-modal-pop`}
      >
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-[17px] font-bold text-[#1d1a18] m-0">{title}</h2>
          <button
            onClick={onClose}
            className="w-8 h-8 rounded-full flex items-center justify-center hover:bg-[#1d1a18]/8 text-[#6e6760] hover:text-[#1d1a18]
              active:scale-90 transition-all duration-200 cursor-pointer"
          >
            <X size={17} />
          </button>
        </div>
        {children}
      </div>
    </div>
  )
}

export function KnowledgeBaseModal({
  docs,
  onUpload,
  onDelete,
  onChatWithDoc,
  uploading,
  promptBanner,
  onClose,
}) {
  const inputRef = useRef(null)

  return (
    <ModalShell title="Knowledge Base" maxWidth="max-w-[540px]" onClose={onClose}>
      {promptBanner && (
        <div className="mb-4 p-3.5 rounded-2xl bg-[#ff4a1c]/8 border border-[#ff4a1c]/22 text-[13px] text-[#9e2708] font-medium">
          Please select and upload a PDF document first to continue.
        </div>
      )}

      <p className="text-[13px] text-[#6e6760] mb-4">
        Upload PDFs here without starting a chat — then type <code className="px-1.5 py-0.5 rounded bg-[#1d1a18]/7 font-mono-code text-[12px]">@</code> in the message box anytime to query a specific PDF.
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
          bg-white/80 hover:bg-white hover:border-[#ff4a1c] hover:-translate-y-0.5 hover:shadow-[0_10px_24px_rgba(255,74,28,0.12)]
          active:scale-[0.99] transition-all duration-200 ease-[cubic-bezier(0.22,1,0.36,1)]
          flex items-center justify-center gap-2 text-[13.5px] font-semibold text-[#1d1a18] cursor-pointer"
      >
        <Upload size={17} className="text-[#ff4a1c]" />
        <span>{uploading ? 'Chunking & Embedding PDF…' : 'Select & Upload PDF to Knowledge Base'}</span>
      </button>

      <div className="mt-5">
        <div className="text-[11px] font-bold uppercase tracking-[0.09em] text-[#6e6760] mb-2">
          Indexed Documents ({docs.length})
        </div>
        {docs.length === 0 ? (
          <p className="text-[13px] text-[#8d857d]">No PDFs indexed yet.</p>
        ) : (
          <div className="flex flex-col gap-2.5 max-h-[290px] overflow-y-auto pr-0.5">
            {docs.map((doc) => (
              <div
                key={doc.source}
                className="p-3.5 rounded-2xl bg-white border border-[#1d1a18]/7 shadow-xs"
              >
                <div className="flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2 min-w-0">
                    <FileText size={15} className="text-[#ff4a1c] shrink-0" />
                    <span className="text-[13.5px] font-bold text-[#1d1a18] truncate">
                      {doc.source}
                    </span>
                  </div>
                  <div className="flex items-center gap-1.5 shrink-0">
                    {onChatWithDoc && (
                      <button
                        onClick={() => onChatWithDoc(doc.source)}
                        className="px-2.5 py-1 rounded-full text-[11px] font-semibold
                          bg-[#ff4a1c]/12 text-[#c2330c] hover:bg-[#ff4a1c]/22 hover:-translate-y-0.5 active:scale-95
                          transition-all duration-200 cursor-pointer"
                      >
                        @{doc.source.slice(0, 12)}…
                      </button>
                    )}
                    <button
                      onClick={() => onDelete(doc.source)}
                      className="p-1.5 rounded-lg hover:bg-[#ff4a1c]/12 text-[#6e6760] hover:text-[#c2330c] active:scale-90 transition-all duration-200 cursor-pointer"
                    >
                      <Trash2 size={14} />
                    </button>
                  </div>
                </div>

                {/* Per-PDF Chunking, Embedding & LLM Telemetry Badges */}
                <div className="mt-2.5 flex flex-wrap gap-1.5 font-mono-code text-[10.5px]">
                  <span className="px-2 py-0.5 rounded-full bg-[#1d1a18]/6 text-[#1d1a18]">
                    {doc.chunks} chunks · {doc.pages || 1}p
                  </span>
                  <span className="px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-800">
                    {doc.vector_dim || 3072}-dim
                  </span>
                  <span className="px-2 py-0.5 rounded-full bg-[#ff4a1c]/10 text-[#c2330c]">
                    {(doc.embedding_model || 'gemini-embedding-001').replace('models/', '')}
                  </span>
                  <span className="px-2 py-0.5 rounded-full bg-amber-500/12 text-amber-900">
                    {doc.chat_model || 'gemini-3.5-flash-lite'}
                  </span>
                  {doc.file_hash && (
                    <span className="px-2 py-0.5 rounded-full bg-[#f4f3ee] text-[#6e6760]">
                      sha256:{doc.file_hash.slice(0, 8)}
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </ModalShell>
  )
}

export function HistoryModal({ history, onSelectEntry, onClearHistory, onClose }) {
  return (
    <ModalShell title="Document & Query History" maxWidth="max-w-[540px]" onClose={onClose}>
      <div className="flex items-center justify-between mb-3">
        <p className="text-[12.5px] text-[#6e6760] m-0">
          Tracks every document you uploaded and queried.
        </p>
        {history.length > 0 && (
          <button
            onClick={onClearHistory}
            className="text-[12px] font-medium text-[#c2330c] hover:underline cursor-pointer"
          >
            Clear all
          </button>
        )}
      </div>

      {history.length === 0 ? (
        <div className="py-10 text-center text-[13.5px] text-[#8d857d]">
          No queries recorded yet. Upload a PDF and ask a question to see your history here.
        </div>
      ) : (
        <div className="flex flex-col gap-2.5 max-h-[380px] overflow-y-auto pr-1">
          {history.map((item) => (
            <div
              key={item.id}
              onClick={() => onSelectEntry(item)}
              className="group p-3.5 rounded-2xl bg-white/90 hover:bg-white border border-[#1d1a18]/7
                hover:border-[#ff4a1c]/35 shadow-xs transition-all cursor-pointer"
            >
              <div className="flex items-start justify-between gap-2">
                <p className="text-[13.5px] font-semibold text-[#1d1a18] m-0 leading-snug line-clamp-2">
                  {item.question}
                </p>
                <ArrowUpRight
                  size={15}
                  className="text-[#8d857d] group-hover:text-[#ff4a1c] shrink-0 mt-0.5 transition-colors"
                />
              </div>

              <div className="flex flex-wrap items-center justify-between gap-2 mt-2.5">
                <div className="flex flex-wrap gap-1.5">
                  {item.documents?.length > 0 ? (
                    item.documents.map((docName, i) => (
                      <span
                        key={i}
                        className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full
                          bg-[#ff4a1c]/10 text-[#c2330c] font-mono-code text-[11px] font-medium"
                      >
                        <FileText size={11} />
                        <span className="max-w-[180px] truncate">{docName}</span>
                      </span>
                    ))
                  ) : (
                    <span className="text-[11px] italic text-[#9a928a]">No document matched</span>
                  )}
                </div>

                <span className="inline-flex items-center gap-1 text-[11px] text-[#8d857d]">
                  <Clock size={11} />
                  {item.timestamp}
                </span>
              </div>
            </div>
          ))}
        </div>
      )}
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
