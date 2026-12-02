import { useEffect, useState } from 'react'
import {
  Play,
  RotateCcw,
  RefreshCw,
  FileUp,
  Fingerprint,
  Scissors,
  Cpu,
  HardDrive,
  Search,
  Database,
  CheckCircle2,
  Loader2,
  Circle,
} from 'lucide-react'

const API = 'http://127.0.0.1:8000'

const DB_STEPS = [
  {
    id: 'trigger_ingest',
    title: '1. Trigger: PDF Upload (POST /ingest)',
    trigger: 'User attaches PDF in UI → FastAPI receives file bytes',
    detail: 'Validates .pdf extension (<20 MB) and saves temporary copy in data/uploads/.',
    icon: FileUp,
  },
  {
    id: 'sha256_check',
    title: '2. SHA-256 Dedupe Check (SQLite)',
    trigger: 'Queries chroma.sqlite3 → embedding_metadata WHERE file_hash = ?',
    detail: 'If exact hash already exists, ChromaDB skips re-embedding completely (0 API quota used).',
    icon: Fingerprint,
  },
  {
    id: 'chunking',
    title: '3. Overlapping Chunking (1000 / 150)',
    trigger: 'PyPDFLoader extracts pages → RecursiveCharacterTextSplitter slices text',
    detail: 'Splits pages into 1,000-char chunks with 150-char overlap so sentences never break awkwardly across boundaries.',
    icon: Scissors,
    showChunkVisual: true,
  },
  {
    id: 'embedding',
    title: '4. Gemini Embeddings (3,072-Dim Vectors)',
    trigger: 'Calls models/gemini-embedding-001 on each chunk',
    detail: 'Converts human text into 3,072 floating-point coordinates capturing semantic meaning.',
    icon: Cpu,
    showVectorVisual: true,
  },
  {
    id: 'dual_write',
    title: '5. Dual-Engine ChromaDB Persistence',
    trigger: 'store.add_documents(chunks, ids=deterministic_chunk_ids)',
    detail: 'Writes simultaneously to chroma.sqlite3 (IDs, text, metadata) AND HNSW *.bin files (3,072-dim vector graph).',
    icon: HardDrive,
    showDualEngine: true,
  },
  {
    id: 'query_trigger',
    title: '6. Query Trigger: Semantic Search (k=6)',
    trigger: 'User sends question → POST /chat/stream → similarity_search(query, k=6)',
    detail: 'Embeds question into 3,072 floats → HNSW finds 6 closest vectors in milliseconds → joins with SQLite for text & page numbers.',
    icon: Search,
  },
]

export default function DatabaseSimulator({ docs = [] }) {
  const [stepStates, setStepStates] = useState({})
  const [simRunning, setSimRunning] = useState(false)
  const [dbData, setDbData] = useState(null)
  const [selectedSource, setSelectedSource] = useState('ALL')
  const [loadingDb, setLoadingDb] = useState(false)

  const fetchDbInspect = async (sourceFilter = selectedSource) => {
    setLoadingDb(true)
    try {
      const qs =
        sourceFilter && sourceFilter !== 'ALL'
          ? `?limit=12&source=${encodeURIComponent(sourceFilter)}`
          : '?limit=12'
      const r = await fetch(`${API}/db/inspect${qs}`)
      if (r.ok) {
        setDbData(await r.json())
      }
    } catch {
      // backend offline
    } finally {
      setLoadingDb(false)
    }
  }

  useEffect(() => {
    fetchDbInspect(selectedSource)
  }, [selectedSource, docs.length])

  const runDbSimulation = async () => {
    if (simRunning) return
    setSimRunning(true)
    setStepStates({})
    const wait = (ms) => new Promise((r) => setTimeout(r, ms))

    try {
      const durations = [480, 520, 680, 720, 760, 650]
      for (let i = 0; i < DB_STEPS.length; i++) {
        const s = DB_STEPS[i]
        setStepStates((prev) => ({ ...prev, [s.id]: 'running' }))
        await wait(durations[i])
        setStepStates((prev) => ({ ...prev, [s.id]: 'done' }))
      }
    } finally {
      setSimRunning(false)
    }
  }

  return (
    <div className="flex-1 overflow-y-auto px-3.5 py-3 space-y-4">
      {/* Simulation Controls */}
      <div className="flex items-center gap-2">
        <button
          onClick={runDbSimulation}
          disabled={simRunning}
          className="flex-1 py-2 px-3 rounded-xl text-[12px] font-semibold text-white
            bg-gradient-to-r from-[#ff5526] to-[#ff7c50] shadow-[0_6px_16px_rgba(255,74,28,0.24)]
            hover:brightness-105 disabled:opacity-50 flex items-center justify-center gap-1.5 cursor-pointer"
        >
          <Play size={12} fill="currentColor" />
          <span>{simRunning ? 'Simulating DB & Vector Flow…' : 'Simulate DB & Vector Flow'}</span>
        </button>
        <button
          onClick={() => setStepStates({})}
          disabled={simRunning}
          className="p-2 rounded-xl bg-white/85 border border-[#1d1a18]/8 text-[#5e5852] hover:text-[#1d1a18] cursor-pointer"
        >
          <RotateCcw size={14} />
        </button>
      </div>

      {/* 6-Stage Interactive Database & Vector Pipeline */}
      <div className="space-y-2">
        {DB_STEPS.map((step) => {
          const Icon = step.icon
          const status = stepStates[step.id] || 'idle'
          const isRunning = status === 'running'
          const isDone = status === 'done'

          return (
            <div
              key={step.id}
              className={`p-3 rounded-2xl border transition-all duration-200 ${
                isRunning
                  ? 'bg-white border-[#ff4a1c]/55 shadow-[0_8px_22px_rgba(255,74,28,0.14)] scale-[1.01]'
                  : isDone
                  ? 'bg-white/94 border-emerald-500/35 shadow-xs'
                  : 'bg-white/70 border-white/90'
              }`}
            >
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-2">
                  <div
                    className={`w-7 h-7 rounded-lg shrink-0 flex items-center justify-center ${
                      isRunning
                        ? 'bg-[#ff4a1c]/15 text-[#c2330c]'
                        : isDone
                        ? 'bg-emerald-500/12 text-emerald-700'
                        : 'bg-[#1d1a18]/6 text-[#5e5852]'
                    }`}
                  >
                    <Icon size={14} />
                  </div>
                  <div className="text-[12.5px] font-bold text-[#1d1a18] leading-tight">
                    {step.title}
                  </div>
                </div>

                {isRunning ? (
                  <Loader2 size={14} className="animate-spin text-[#ff4a1c] shrink-0" />
                ) : isDone ? (
                  <CheckCircle2 size={14} className="text-emerald-600 shrink-0" />
                ) : (
                  <Circle size={11} className="text-[#b6afa7] shrink-0 mt-0.5" />
                )}
              </div>

              <div className="mt-1.5 px-2 py-1 rounded-lg bg-[#f4f3ee] font-mono-code text-[10.5px] text-[#4a443f]">
                {step.trigger}
              </div>

              <p className="text-[11.5px] text-[#6e6760] m-0 mt-1.5 leading-snug">
                {step.detail}
              </p>

              {/* Visual Overlapping Chunk Diagram */}
              {step.showChunkVisual && (
                <div className="mt-2 flex items-center gap-1 font-mono-code text-[9.5px]">
                  <div className="flex-1 py-1 px-1.5 rounded-lg bg-[#1d1a18]/8 text-[#1d1a18] text-center">
                    Chunk 0 (1000)
                  </div>
                  <div className="px-1.5 py-1 rounded-lg bg-[#ff4a1c]/15 text-[#c2330c] font-bold">
                    +150
                  </div>
                  <div className="flex-1 py-1 px-1.5 rounded-lg bg-[#1d1a18]/8 text-[#1d1a18] text-center">
                    Chunk 1 (1000)
                  </div>
                </div>
              )}

              {/* Visual Vector Transformation */}
              {step.showVectorVisual && (
                <div className="mt-2 px-2.5 py-1.5 rounded-lg bg-[#1d1a18] text-[#ffd4c4] font-mono-code text-[10px] truncate">
                  "Software Engineer…" → [0.0142, -0.0318, 0.0521, … 3072 floats]
                </div>
              )}

              {/* Visual Dual-Engine ChromaDB Split */}
              {step.showDualEngine && (
                <div className="mt-2 grid grid-cols-2 gap-1.5 text-[10.5px]">
                  <div className="p-2 rounded-xl bg-emerald-50/80 border border-emerald-200/70">
                    <div className="font-bold text-emerald-900 font-mono-code">chroma.sqlite3</div>
                    <div className="text-emerald-800/80 text-[10px] mt-0.5">
                      IDs · text · source · page · file_hash
                    </div>
                  </div>
                  <div className="p-2 rounded-xl bg-orange-50/80 border border-orange-200/70">
                    <div className="font-bold text-[#9e2708] font-mono-code">HNSW *.bin</div>
                    <div className="text-[#9e2708]/80 text-[10px] mt-0.5">
                      3,072-dim vector graph index
                    </div>
                  </div>
                </div>
              )}
            </div>
          )
        })}
      </div>

      {/* Live ChromaDB Inspector (Real Chunks & Real Vector Floats!) */}
      <div className="pt-3 border-t border-[#1d1a18]/10">
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center gap-1.5">
            <Database size={14} className="text-[#ff4a1c]" />
            <span className="text-[11px] font-bold uppercase tracking-[0.09em] text-[#1d1a18]">
              Live ChromaDB Explorer
            </span>
          </div>
          <button
            onClick={() => fetchDbInspect(selectedSource)}
            disabled={loadingDb}
            className="inline-flex items-center gap-1 px-2 py-1 rounded-lg text-[11px] font-semibold
              bg-white/85 border border-[#1d1a18]/8 text-[#5e5852] hover:text-[#1d1a18] cursor-pointer"
          >
            <RefreshCw size={11} className={loadingDb ? 'animate-spin' : ''} />
            <span>Refresh</span>
          </button>
        </div>

        {/* Per-PDF Filter Pills (Inspect Each PDF's Own Chunks & Embeddings) */}
        {docs.length > 0 && (
          <div className="flex flex-wrap gap-1.5 mb-2.5">
            <button
              onClick={() => setSelectedSource('ALL')}
              className={`px-2.5 py-1 rounded-full text-[10.5px] font-semibold transition-all cursor-pointer ${
                selectedSource === 'ALL'
                  ? 'bg-[#1d1a18] text-white'
                  : 'bg-white/80 text-[#5e5852] border border-[#1d1a18]/8 hover:bg-white'
              }`}
            >
              All PDFs ({docs.length})
            </button>
            {docs.map((d) => (
              <button
                key={d.source}
                onClick={() => setSelectedSource(d.source)}
                className={`px-2.5 py-1 rounded-full text-[10.5px] font-semibold transition-all cursor-pointer max-w-[160px] truncate ${
                  selectedSource === d.source
                    ? 'bg-[#ff4a1c] text-white'
                    : 'bg-white/80 text-[#5e5852] border border-[#1d1a18]/8 hover:bg-white'
                }`}
              >
                {d.source} ({d.chunks})
              </button>
            ))}
          </div>
        )}

        {dbData ? (
          <>
            <div className="grid grid-cols-3 gap-1.5 mb-2.5">
              <div className="p-2 rounded-xl bg-white/85 border border-white text-center">
                <div className="text-[9.5px] uppercase text-[#6e6760]">Collection</div>
                <div className="text-[11.5px] font-bold font-mono-code text-[#1d1a18] truncate">
                  {dbData.collection}
                </div>
              </div>
              <div className="p-2 rounded-xl bg-white/85 border border-white text-center">
                <div className="text-[9.5px] uppercase text-[#6e6760]">Vector Dim</div>
                <div className="text-[12px] font-bold font-mono-code text-[#c2330c]">
                  {dbData.vector_dim}
                </div>
              </div>
              <div className="p-2 rounded-xl bg-white/85 border border-white text-center">
                <div className="text-[9.5px] uppercase text-[#6e6760]">Stored Chunks</div>
                <div className="text-[12px] font-bold font-mono-code text-emerald-700">
                  {dbData.total_chunks}
                </div>
              </div>
            </div>

            {dbData.chunks.length === 0 ? (
              <div className="p-3 rounded-xl bg-white/60 text-center text-[12px] text-[#7a736b]">
                No chunks stored yet. Upload a PDF to watch live chunks & 3,072-dim vectors appear here!
              </div>
            ) : (
              <div className="space-y-2">
                {dbData.chunks.map((c) => (
                  <div
                    key={c.id}
                    className="p-2.5 rounded-xl bg-white/92 border border-white shadow-xs"
                  >
                    <div className="flex items-center justify-between gap-1 font-mono-code text-[10px]">
                      <span className="px-1.5 py-0.5 rounded bg-[#ff4a1c]/10 text-[#c2330c] font-semibold truncate">
                        {c.source} · p.{c.page ?? '?'}
                      </span>
                      <span className="text-[#7a736b] shrink-0">{c.char_count} chars</span>
                    </div>
                    <div className="font-mono-code text-[9.5px] text-[#8d857d] mt-1 truncate">
                      ID: {c.id}
                    </div>
                    <p className="text-[11px] text-[#4a443f] m-0 mt-1 line-clamp-2 leading-snug">
                      {c.preview}…
                    </p>
                    {c.vector_preview?.length > 0 && (
                      <div className="mt-1.5 px-2 py-1 rounded-lg bg-[#1d1a18] text-[#ffd4c4] font-mono-code text-[9.5px] truncate">
                        vec[0..7]: [{c.vector_preview.join(', ')}, …]
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </>
        ) : (
          <div className="p-3 rounded-xl bg-white/60 text-center text-[12px] text-[#7a736b]">
            Loading live ChromaDB stats…
          </div>
        )}
      </div>
    </div>
  )
}
