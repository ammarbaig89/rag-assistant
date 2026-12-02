import { useEffect, useState } from 'react'
import {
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

export const DB_STEPS = [
  {
    id: 'trigger_ingest',
    shortLabel: 'PDF Trigger',
    tech: 'POST /ingest',
    title: '1. Trigger: PDF Upload',
    trigger: 'User uploads PDF → FastAPI validates .pdf (<20 MB)',
    detail:
      'Receives raw PDF bytes via multipart upload and stages a temporary file under data/uploads/.',
    icon: FileUp,
  },
  {
    id: 'sha256_check',
    shortLabel: 'SHA-256 Dedupe',
    tech: 'chroma.sqlite3',
    title: '2. SHA-256 Deduplication',
    trigger: 'SELECT FROM embedding_metadata WHERE file_hash = ?',
    detail:
      'Hashes the PDF bytes. If this exact file is already indexed, ChromaDB skips re-embedding completely (0 API calls).',
    icon: Fingerprint,
  },
  {
    id: 'chunking',
    shortLabel: 'Chunking',
    tech: '1000ch / 150 ovlp',
    title: '3. Overlapping Text Chunking',
    trigger: 'PyPDFLoader → RecursiveCharacterTextSplitter(1000, 150)',
    detail:
      'Extracts each page and slices text into 1,000-character chunks with 150-char overlap so sentences stay intact.',
    icon: Scissors,
    showChunkVisual: true,
  },
  {
    id: 'embedding',
    shortLabel: 'Embeddings',
    tech: 'gemini-emb · 3072d',
    title: '4. Gemini Vector Embeddings',
    trigger: 'models/gemini-embedding-001 → 3,072 floats/chunk',
    detail:
      'Transforms each text chunk into 3,072 floating-point coordinates representing semantic meaning.',
    icon: Cpu,
    showVectorVisual: true,
  },
  {
    id: 'sqlite_write',
    shortLabel: 'chroma.sqlite3',
    tech: 'IDs · Text · Meta',
    title: '5a. SQLite Metadata Store',
    trigger: 'INSERT INTO embeddings & embedding_metadata',
    detail:
      'Persists deterministic chunk IDs (<hash>-chunk-N), original filename, page number, SHA-256 hash, and raw chunk text.',
    icon: Database,
  },
  {
    id: 'hnsw_write',
    shortLabel: 'HNSW *.bin',
    tech: '3072-dim Graph',
    title: '5b. HNSW Vector Graph Index',
    trigger: 'Writes chroma_db/<uuid>/data_level0.bin',
    detail:
      'Stores the 3,072-float vectors in a fast binary nearest-neighbor graph for millisecond similarity search.',
    icon: HardDrive,
  },
  {
    id: 'query_trigger',
    shortLabel: 'Vector Search',
    tech: 'Cosine Top k=6',
    title: '6. Query Trigger: Semantic Search',
    trigger: 'POST /chat/stream → similarity_search(query, k=6, filter)',
    detail:
      'Embeds the user question, finds the 6 closest vectors in HNSW (respecting any @PDF filter), and joins with SQLite for text & page numbers.',
    icon: Search,
  },
]

const DB_MAP = Object.fromEntries(DB_STEPS.map((s) => [s.id, s]))

function getDbNodeStyle(status) {
  if (status === 'running') {
    return { fill: '#ffffff', stroke: '#ff4a1c', strokeWidth: 2.3, text: '#1d1a18', sub: '#c2330c', dot: '#ff4a1c', pulse: true }
  }
  if (status === 'done') {
    return { fill: '#ffffff', stroke: '#10b981', strokeWidth: 2, text: '#1d1a18', sub: '#047857', dot: '#10b981', pulse: false }
  }
  return { fill: 'rgba(255,255,255,0.85)', stroke: 'rgba(29,26,24,0.16)', strokeWidth: 1.4, text: '#1d1a18', sub: '#7a736b', dot: '#b6afa7', pulse: false }
}

function DbSvgNode({ id, x, y, w, h, stepStates, selectedId, onSelect }) {
  const meta = DB_MAP[id]
  const status = stepStates[id] || 'idle'
  const vis = getDbNodeStyle(status)
  const isSelected = selectedId === id

  return (
    <g onClick={() => onSelect(id)} className="cursor-pointer">
      {vis.pulse && (
        <rect
          x={x - 4}
          y={y - 4}
          width={w + 8}
          height={h + 8}
          rx={15}
          fill="none"
          stroke="#ff4a1c"
          strokeOpacity="0.28"
          strokeWidth="5"
        />
      )}
      <rect
        x={x}
        y={y}
        width={w}
        height={h}
        rx={12}
        fill={vis.fill}
        stroke={isSelected ? '#1d1a18' : vis.stroke}
        strokeWidth={isSelected ? 2.2 : vis.strokeWidth}
      />
      <circle cx={x + 13} cy={y + 17} r={3.8} fill={vis.dot} />
      <text
        x={x + 23}
        y={y + 21}
        fill={vis.text}
        fontSize="11.5"
        fontWeight="700"
        fontFamily="Plus Jakarta Sans, sans-serif"
      >
        {meta.shortLabel}
      </text>
      <text
        x={x + 13}
        y={y + 37}
        fill={vis.sub}
        fontSize="9.5"
        fontWeight="500"
        fontFamily="JetBrains Mono, monospace"
      >
        {meta.tech}
      </text>
    </g>
  )
}

export default function DatabaseSimulator({
  docs = [],
  format = 'graph', // 'graph' | 'steps'
  stepStates = {},
  compact = false,
}) {
  const [selectedId, setSelectedId] = useState('chunking')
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

  const runningId = DB_STEPS.find((s) => stepStates[s.id] === 'running')?.id
  const activeId = runningId || selectedId
  const activeMeta = DB_MAP[activeId] || DB_STEPS[0]
  const activeStatus = stepStates[activeId] || 'idle'

  const edgeActive = (a, b) =>
    stepStates[b] === 'running' || (stepStates[a] === 'done' && stepStates[b] === 'done')
  const edgeCol = (on) => (on ? '#10b981' : 'rgba(29,26,24,0.18)')

  return (
    <div className={compact ? 'space-y-3' : 'flex-1 overflow-y-auto px-3.5 py-3 space-y-4'}>
      {format === 'graph' ? (
        <div className="space-y-2.5">
          {/* Visual SVG Node-and-Edge ChromaDB Architecture Graph */}
          <svg
            viewBox="0 0 398 446"
            className="w-full h-auto block select-none"
            role="img"
            aria-label="ChromaDB Chunking, Embedding, and Dual-Engine Storage Graph"
          >
            <defs>
              <marker
                id="db-arrow-idle"
                viewBox="0 0 10 10"
                refX="8"
                refY="5"
                markerWidth="6"
                markerHeight="6"
                orient="auto-start-reverse"
              >
                <path d="M 0 1 L 10 5 L 0 9 z" fill="rgba(29,26,24,0.24)" />
              </marker>
              <marker
                id="db-arrow-ok"
                viewBox="0 0 10 10"
                refX="8"
                refY="5"
                markerWidth="6"
                markerHeight="6"
                orient="auto-start-reverse"
              >
                <path d="M 0 1 L 10 5 L 0 9 z" fill="#10b981" />
              </marker>
            </defs>

            <rect
              x="6"
              y="4"
              width="386"
              height="436"
              rx="18"
              fill="rgba(255,255,255,0.46)"
              stroke="rgba(16,185,129,0.22)"
            />
            <text
              x="18"
              y="22"
              fill="#047857"
              fontSize="9.5"
              fontWeight="700"
              letterSpacing="0.08em"
              fontFamily="Plus Jakarta Sans, sans-serif"
            >
              CHROMADB · CHUNKING, EMBEDDINGS &amp; DUAL-ENGINE STORAGE
            </text>

            {/* Row 1: PDF Trigger -> SHA-256 Dedupe */}
            <line
              x1="184"
              y1="56"
              x2="210"
              y2="56"
              stroke={edgeCol(edgeActive('trigger_ingest', 'sha256_check'))}
              strokeWidth="2"
              className={stepStates.sha256_check === 'running' ? 'edge-flow' : ''}
              markerEnd={
                edgeActive('trigger_ingest', 'sha256_check') ? 'url(#db-arrow-ok)' : 'url(#db-arrow-idle)'
              }
            />

            {/* SHA-256 -> Chunking */}
            <path
              d="M 298 80 C 298 98, 199 94, 199 112"
              fill="none"
              stroke={edgeCol(edgeActive('sha256_check', 'chunking'))}
              strokeWidth="2"
              className={stepStates.chunking === 'running' ? 'edge-flow' : ''}
              markerEnd={edgeActive('sha256_check', 'chunking') ? 'url(#db-arrow-ok)' : 'url(#db-arrow-idle)'}
            />

            {/* Chunking -> Embeddings */}
            <line
              x1="199"
              y1="162"
              x2="199"
              y2="184"
              stroke={edgeCol(edgeActive('chunking', 'embedding'))}
              strokeWidth="2"
              className={stepStates.embedding === 'running' ? 'edge-flow' : ''}
              markerEnd={edgeActive('chunking', 'embedding') ? 'url(#db-arrow-ok)' : 'url(#db-arrow-idle)'}
            />

            {/* Embeddings -> Dual Write Fork (SQLite Left + HNSW Right) */}
            <path
              d="M 155 234 C 155 252, 102 250, 102 272"
              fill="none"
              stroke={edgeCol(edgeActive('embedding', 'sqlite_write'))}
              strokeWidth="2"
              className={stepStates.sqlite_write === 'running' ? 'edge-flow' : ''}
              markerEnd={edgeActive('embedding', 'sqlite_write') ? 'url(#db-arrow-ok)' : 'url(#db-arrow-idle)'}
            />
            <path
              d="M 243 234 C 243 252, 296 250, 296 272"
              fill="none"
              stroke={edgeCol(edgeActive('embedding', 'hnsw_write'))}
              strokeWidth="2"
              className={stepStates.hnsw_write === 'running' ? 'edge-flow' : ''}
              markerEnd={edgeActive('embedding', 'hnsw_write') ? 'url(#db-arrow-ok)' : 'url(#db-arrow-idle)'}
            />

            {/* Dual Engine Join -> Query Trigger (Vector Search) */}
            <path
              d="M 102 324 C 102 346, 165 346, 165 372"
              fill="none"
              stroke={edgeCol(edgeActive('sqlite_write', 'query_trigger'))}
              strokeWidth="2"
              strokeDasharray="4 3"
              markerEnd={edgeActive('sqlite_write', 'query_trigger') ? 'url(#db-arrow-ok)' : 'url(#db-arrow-idle)'}
            />
            <path
              d="M 296 324 C 296 346, 233 346, 233 372"
              fill="none"
              stroke={edgeCol(edgeActive('hnsw_write', 'query_trigger'))}
              strokeWidth="2"
              strokeDasharray="4 3"
              className={stepStates.query_trigger === 'running' ? 'edge-flow' : ''}
              markerEnd={edgeActive('hnsw_write', 'query_trigger') ? 'url(#db-arrow-ok)' : 'url(#db-arrow-idle)'}
            />

            {/* DB Graph Nodes */}
            <DbSvgNode id="trigger_ingest" x={16} y={32} w={168} h={48} stepStates={stepStates} selectedId={activeId} onSelect={setSelectedId} />
            <DbSvgNode id="sha256_check" x={214} y={32} w={168} h={48} stepStates={stepStates} selectedId={activeId} onSelect={setSelectedId} />
            <DbSvgNode id="chunking" x={94} y={114} w={210} h={48} stepStates={stepStates} selectedId={activeId} onSelect={setSelectedId} />
            <DbSvgNode id="embedding" x={94} y={186} w={210} h={48} stepStates={stepStates} selectedId={activeId} onSelect={setSelectedId} />
            <DbSvgNode id="sqlite_write" x={18} y={274} w={168} h={50} stepStates={stepStates} selectedId={activeId} onSelect={setSelectedId} />
            <DbSvgNode id="hnsw_write" x={212} y={274} w={168} h={50} stepStates={stepStates} selectedId={activeId} onSelect={setSelectedId} />
            <DbSvgNode id="query_trigger" x={84} y={374} w={230} h={50} stepStates={stepStates} selectedId={activeId} onSelect={setSelectedId} />
          </svg>

          {/* Plain-English Active DB Node Inspector */}
          <div className="p-3 rounded-2xl bg-white/92 border border-white shadow-xs">
            <div className="flex items-center justify-between gap-2 mb-1">
              <span className="text-[12.5px] font-bold text-[#1d1a18]">{activeMeta.title}</span>
              <span className="text-[10.5px] font-semibold uppercase text-emerald-700">
                {activeStatus}
              </span>
            </div>
            <div className="mb-1.5 px-2 py-1 rounded-lg bg-[#f4f3ee] font-mono-code text-[10.5px] text-[#4a443f]">
              {activeMeta.trigger}
            </div>
            <p className="text-[11.5px] text-[#5e5852] leading-relaxed m-0">
              {activeMeta.detail}
            </p>
          </div>
        </div>
      ) : (
        /* Detailed Step-by-Step DB Cards */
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
                    ? 'bg-white border-[#ff4a1c]/55 shadow-[0_8px_22px_rgba(255,74,28,0.14)]'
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

                {step.showVectorVisual && (
                  <div className="mt-2 px-2.5 py-1.5 rounded-lg bg-[#1d1a18] text-[#ffd4c4] font-mono-code text-[10px] truncate">
                    "Software Engineer…" → [0.0142, -0.0318, 0.0521, … 3072 floats]
                  </div>
                )}
              </div>
            )
          })}
        </div>
      )}

      {/* Live Per-PDF ChromaDB Explorer */}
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
                No chunks stored yet. Upload a PDF to watch live chunks &amp; 3,072-dim vectors appear here!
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
