import { useState } from 'react'
import DatabaseSimulator from './DatabaseSimulator'
import {
  X,
  Play,
  RotateCcw,
  Database,
  FileUp,
  Search,
  ShieldCheck,
  GitBranch,
  RefreshCw,
  Sparkles,
  AlertOctagon,
  Activity,
  ExternalLink,
  CheckCircle2,
  Loader2,
  Circle,
  Workflow,
  List,
} from 'lucide-react'

export const PIPELINE_STAGES = [
  {
    id: 'upload',
    phase: 'Indexing (Offline)',
    tier: 'Core',
    shortLabel: 'Upload PDF',
    tech: 'FastAPI · SHA-256',
    title: '1. PDF Upload & Deduplication',
    simpleExplain:
      'Checks that your file is a valid PDF and creates a unique fingerprint (SHA-256). If you already uploaded the exact same PDF, it skips re-indexing to save time and API quota.',
    icon: FileUp,
  },
  {
    id: 'chunk_embed',
    phase: 'Indexing (Offline)',
    tier: 'Core',
    shortLabel: 'Chunk & Embed',
    tech: 'PyPDF · Gemini · ChromaDB',
    title: '2. Split & Store Vectors',
    simpleExplain:
      'Breaks your PDF into small 1,000-character pieces, turns each piece into meaning-based numbers (embeddings) using Gemini, and saves them inside ChromaDB.',
    icon: Database,
  },
  {
    id: 'retrieve',
    phase: 'Query & Corrective RAG (Online)',
    tier: 'Core',
    shortLabel: 'Retrieve',
    tech: 'ChromaDB · Top k=6',
    title: '3. Find Matching Passages',
    simpleExplain:
      'Searches ChromaDB by meaning (not just exact keywords) to pull the 6 most relevant paragraphs from your PDFs.',
    icon: Search,
  },
  {
    id: 'grade',
    phase: 'Query & Corrective RAG (Online)',
    tier: 'Secondary',
    shortLabel: 'Grade Docs',
    tech: 'Gemini 3.5 Flash Lite',
    title: '4. Check Relevance',
    simpleExplain:
      'Gemini reads all 6 retrieved passages in a single fast call and throws away any irrelevant noise before writing an answer.',
    icon: ShieldCheck,
  },
  {
    id: 'router',
    phase: 'Query & Corrective RAG (Online)',
    tier: 'Secondary',
    shortLabel: 'Router',
    tech: 'LangGraph Edge',
    title: '5. LangGraph Decision Router',
    simpleExplain:
      'Checks if any relevant passages survived grading. If YES → go straight to writing the answer. If NO → trigger a fallback instead of guessing.',
    icon: GitBranch,
  },
  {
    id: 'rewrite',
    phase: 'Query & Corrective RAG (Online)',
    tier: 'Fallback 1',
    shortLabel: 'Rewrite Query',
    tech: 'Gemini · Max 1 Retry',
    title: '6. Fallback 1: Rewrite & Retry',
    simpleExplain:
      'If nothing matched the first time, Gemini rephrases your question into a clearer search query and loops back to Retrieve one more time.',
    icon: RefreshCw,
  },
  {
    id: 'abstain',
    phase: 'Query & Corrective RAG (Online)',
    tier: 'Fallback 2',
    shortLabel: 'Safe Abstain',
    tech: 'Zero-Hallucination Guard',
    title: '7. Fallback 2: Safe Abstention',
    simpleExplain:
      'If the PDFs still do not contain the answer after retrying, the system immediately tells you it does not know — spending 0 LLM tokens and never making up facts.',
    icon: AlertOctagon,
  },
  {
    id: 'generate',
    phase: 'Query & Corrective RAG (Online)',
    tier: 'Core',
    shortLabel: 'Generate (SSE)',
    tech: 'Gemini · FastAPI SSE',
    title: '8. Stream Grounded Answer',
    simpleExplain:
      'Gemini writes a clear, structured answer using ONLY the verified PDF passages and streams each word live to your screen with page citations.',
    icon: Sparkles,
  },
  {
    id: 'langsmith',
    phase: 'Observability & Evaluation',
    tier: 'Observability',
    shortLabel: 'LangSmith',
    tech: 'Traces · Latency · Evals',
    title: '9. LangSmith Observability',
    simpleExplain:
      'Watches the entire LangGraph run in the background — recording every retrieved chunk, grader verdict, rewritten query, and millisecond timing for debugging.',
    icon: Activity,
  },
]

const STAGE_MAP = Object.fromEntries(PIPELINE_STAGES.map((s) => [s.id, s]))

const TIER_STYLES = {
  Core: 'bg-[#1d1a18]/7 text-[#1d1a18]',
  Secondary: 'bg-amber-500/12 text-amber-800',
  'Fallback 1': 'bg-[#ff4a1c]/12 text-[#c2330c]',
  'Fallback 2': 'bg-rose-500/12 text-rose-800',
  Observability: 'bg-emerald-500/12 text-emerald-800',
}

function getNodeVisual(status) {
  switch (status) {
    case 'running':
      return {
        fill: '#ffffff',
        stroke: '#ff4a1c',
        strokeWidth: 2.4,
        text: '#1d1a18',
        sub: '#c2330c',
        dot: '#ff4a1c',
        pulse: true,
      }
    case 'fallback':
      return {
        fill: '#fff4f0',
        stroke: '#ff4a1c',
        strokeWidth: 2,
        text: '#9e2708',
        sub: '#c2330c',
        dot: '#ff4a1c',
        pulse: false,
      }
    case 'done':
    case 'active':
      return {
        fill: '#ffffff',
        stroke: '#10b981',
        strokeWidth: 2,
        text: '#1d1a18',
        sub: '#047857',
        dot: '#10b981',
        pulse: status === 'active',
      }
    case 'skipped':
      return {
        fill: 'rgba(255,255,255,0.45)',
        stroke: 'rgba(29,26,24,0.12)',
        strokeWidth: 1.2,
        text: '#9a928a',
        sub: '#b6afa7',
        dot: '#cbd5e1',
        pulse: false,
      }
    default:
      return {
        fill: 'rgba(255,255,255,0.82)',
        stroke: 'rgba(29,26,24,0.16)',
        strokeWidth: 1.4,
        text: '#1d1a18',
        sub: '#7a736b',
        dot: '#b6afa7',
        pulse: false,
      }
  }
}

function StatusBadge({ status, ms }) {
  if (status === 'running') {
    return (
      <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-[#ff4a1c]">
        <Loader2 size={12} className="animate-spin" />
        Running
      </span>
    )
  }
  if (status === 'done') {
    return (
      <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-emerald-700 font-mono-code">
        <CheckCircle2 size={12} />
        {ms != null ? `${ms}ms` : 'Done'}
      </span>
    )
  }
  if (status === 'fallback') {
    return (
      <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-[#c2330c]">
        <AlertOctagon size={12} />
        Triggered
      </span>
    )
  }
  if (status === 'active') {
    return (
      <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-emerald-700">
        <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
        Tracing
      </span>
    )
  }
  if (status === 'skipped') {
    return <span className="text-[11px] text-[#9a928a]">Skipped</span>
  }
  return (
    <span className="inline-flex items-center gap-1 text-[11px] text-[#9a928a]">
      <Circle size={10} />
      Idle
    </span>
  )
}

function GraphNode({ id, x, y, w, h, traceState, selectedId, onSelect }) {
  const meta = STAGE_MAP[id]
  const live = traceState[id] || { status: 'idle' }
  const vis = getNodeVisual(live.status)
  const isSelected = selectedId === id

  const rightTag =
    live.status === 'done' && live.ms != null
      ? `${live.ms}ms`
      : live.status === 'running'
      ? 'LIVE'
      : live.status === 'fallback'
      ? 'FALLBACK'
      : live.status === 'skipped'
      ? 'SKIP'
      : ''

  return (
    <g
      onClick={() => onSelect(id)}
      className="cursor-pointer"
      style={{ transition: 'transform 0.2s ease' }}
    >
      {/* Active outer glow */}
      {vis.pulse && (
        <rect
          x={x - 4}
          y={y - 4}
          width={w + 8}
          height={h + 8}
          rx={16}
          fill="none"
          stroke={vis.stroke}
          strokeOpacity="0.28"
          strokeWidth="5"
        />
      )}

      {/* Main Glass Node Card */}
      <rect
        x={x}
        y={y}
        width={w}
        height={h}
        rx={13}
        fill={vis.fill}
        stroke={isSelected ? '#1d1a18' : vis.stroke}
        strokeWidth={isSelected ? 2.2 : vis.strokeWidth}
      />

      {/* Status dot */}
      <circle cx={x + 14} cy={y + 18} r={4} fill={vis.dot} />

      {/* Node Title */}
      <text
        x={x + 25}
        y={y + 22}
        fill={vis.text}
        fontSize="12"
        fontWeight="700"
        fontFamily="Plus Jakarta Sans, sans-serif"
      >
        {meta.shortLabel}
      </text>

      {/* Tech subtitle */}
      <text
        x={x + 14}
        y={y + 39}
        fill={vis.sub}
        fontSize="9.8"
        fontWeight="500"
        fontFamily="JetBrains Mono, monospace"
      >
        {meta.tech}
      </text>

      {/* Right pill timing/status */}
      {rightTag && (
        <text
          x={x + w - 10}
          y={y + 21}
          textAnchor="end"
          fill={vis.sub}
          fontSize="9.5"
          fontWeight="700"
          fontFamily="JetBrains Mono, monospace"
        >
          {rightTag}
        </text>
      )}
    </g>
  )
}

export default function PipelineDrawer({
  open,
  onClose,
  docs = [],
  traceState,
  onRunSimulation,
  onResetTrace,
  simulating,
}) {
  const [scenario, setScenario] = useState('happy')
  const [viewMode, setViewMode] = useState('graph') // 'graph' | 'list'
  const [selectedId, setSelectedId] = useState(null)

  if (!open) return null

  // Automatically highlight the currently running node, or fallback to user selection / 'retrieve'
  const runningId = PIPELINE_STAGES.find((s) => traceState[s.id]?.status === 'running')?.id
  const activeInspectId = runningId || selectedId || 'retrieve'
  const inspectMeta = STAGE_MAP[activeInspectId]
  const inspectLive = traceState[activeInspectId] || { status: 'idle', detail: '' }

  // Helper to check if an edge should animate/highlight
  const isEdgeActive = (fromId, toId) => {
    const a = traceState[fromId]?.status
    const b = traceState[toId]?.status
    return (
      b === 'running' ||
      b === 'fallback' ||
      ((a === 'done' || a === 'fallback') && (b === 'done' || b === 'fallback'))
    )
  }

  const edgeColor = (active, isFallbackEdge = false) => {
    if (!active) return 'rgba(29, 26, 24, 0.16)'
    return isFallbackEdge ? '#ff4a1c' : '#10b981'
  }

  const phases = [
    'Indexing (Offline)',
    'Query & Corrective RAG (Online)',
    'Observability & Evaluation',
  ]

  return (
    <aside
      className="h-full w-[430px] shrink-0 flex flex-col border-l border-white/90
        backdrop-blur-2xl bg-gradient-to-b from-white/80 via-[#f9f8f4]/72 to-[#fff7f2]/76
        shadow-[-10px_0_36px_rgba(29,26,24,0.06)] animate-fade-up z-20"
    >
      {/* Header */}
      <div className="px-4 py-3 border-b border-[#1d1a18]/8 flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <Workflow size={16} className="text-[#ff4a1c]" />
            <h2 className="text-[14.5px] font-bold text-[#1d1a18] m-0">
              LangGraph RAG Architecture
            </h2>
          </div>
          <p className="text-[11px] text-[#6e6760] m-0 mt-0.5">
            Live node-state flow · click any node to inspect
          </p>
        </div>

        <div className="flex items-center gap-1.5">
          {/* Graph / DB Flow / Steps View Switch */}
          <div className="flex bg-[#1d1a18]/6 p-0.5 rounded-lg">
            <button
              onClick={() => setViewMode('graph')}
              className={`px-2 py-1 rounded-md text-[11px] font-semibold flex items-center gap-1 cursor-pointer transition-all ${
                viewMode === 'graph'
                  ? 'bg-white text-[#1d1a18] shadow-xs'
                  : 'text-[#6e6760] hover:text-[#1d1a18]'
              }`}
            >
              <Workflow size={12} />
              Graph
            </button>
            <button
              onClick={() => setViewMode('db')}
              className={`px-2 py-1 rounded-md text-[11px] font-semibold flex items-center gap-1 cursor-pointer transition-all ${
                viewMode === 'db'
                  ? 'bg-white text-[#1d1a18] shadow-xs'
                  : 'text-[#6e6760] hover:text-[#1d1a18]'
              }`}
            >
              <Database size={12} />
              DB Flow
            </button>
            <button
              onClick={() => setViewMode('list')}
              className={`px-2 py-1 rounded-md text-[11px] font-semibold flex items-center gap-1 cursor-pointer transition-all ${
                viewMode === 'list'
                  ? 'bg-white text-[#1d1a18] shadow-xs'
                  : 'text-[#6e6760] hover:text-[#1d1a18]'
              }`}
            >
              <List size={12} />
              Steps
            </button>
          </div>

          <button
            onClick={onClose}
            className="w-7 h-7 rounded-full flex items-center justify-center hover:bg-[#1d1a18]/8 text-[#6e6760] cursor-pointer"
          >
            <X size={15} />
          </button>
        </div>
      </div>

      {/* Scenario & Async Simulation Controls (Graph & Steps views) */}
      {viewMode !== 'db' && (
        <div className="px-4 py-2.5 border-b border-[#1d1a18]/8 bg-white/45 flex flex-col gap-2">
          <div className="flex items-center gap-1.5">
            {[
              { id: 'happy', label: 'Core Flow' },
              { id: 'rewrite', label: 'Fallback: Rewrite' },
              { id: 'abstain', label: 'Fallback: Abstain' },
            ].map((opt) => (
              <button
                key={opt.id}
                onClick={() => setScenario(opt.id)}
                disabled={simulating}
                className={`flex-1 py-1.5 px-2 rounded-lg text-[11px] font-semibold transition-all cursor-pointer ${
                  scenario === opt.id
                    ? 'bg-[#1d1a18] text-white shadow-xs'
                    : 'bg-white/80 text-[#5e5852] hover:bg-white border border-[#1d1a18]/8'
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => onRunSimulation(scenario)}
              disabled={simulating}
              className="flex-1 py-1.5 px-3 rounded-xl text-[12px] font-semibold text-white
                bg-gradient-to-r from-[#ff5526] to-[#ff7c50] shadow-[0_6px_16px_rgba(255,74,28,0.24)]
                hover:brightness-105 disabled:opacity-50 flex items-center justify-center gap-1.5 cursor-pointer"
            >
              <Play size={12} fill="currentColor" />
              <span>{simulating ? 'Simulating Live Flow…' : 'Simulate Async Flow'}</span>
            </button>
            <button
              onClick={onResetTrace}
              disabled={simulating}
              className="p-1.5 rounded-xl bg-white/85 border border-[#1d1a18]/8 text-[#5e5852] hover:text-[#1d1a18] cursor-pointer"
            >
              <RotateCcw size={14} />
            </button>
          </div>
        </div>
      )}

      {viewMode === 'db' ? (
        <DatabaseSimulator docs={docs} />
      ) : viewMode === 'graph' ? (
        <div className="flex-1 flex flex-col overflow-y-auto px-3 py-3">
          {/* Interactive Visual Node-and-Edge LangGraph Diagram */}
          <svg
            viewBox="0 0 398 555"
            className="w-full h-auto shrink-0 select-none"
            role="img"
            aria-label="Live LangGraph RAG Architecture Flow"
          >
            <defs>
              <marker
                id="arrow-idle"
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
                id="arrow-ok"
                viewBox="0 0 10 10"
                refX="8"
                refY="5"
                markerWidth="6"
                markerHeight="6"
                orient="auto-start-reverse"
              >
                <path d="M 0 1 L 10 5 L 0 9 z" fill="#10b981" />
              </marker>
              <marker
                id="arrow-fb"
                viewBox="0 0 10 10"
                refX="8"
                refY="5"
                markerWidth="6"
                markerHeight="6"
                orient="auto-start-reverse"
              >
                <path d="M 0 1 L 10 5 L 0 9 z" fill="#ff4a1c" />
              </marker>
            </defs>

            {/* Zone 1 Background: Offline PDF Indexing */}
            <rect
              x="6"
              y="4"
              width="386"
              height="82"
              rx="16"
              fill="rgba(255,255,255,0.42)"
              stroke="rgba(29,26,24,0.08)"
              strokeDasharray="4 4"
            />
            <text
              x="18"
              y="21"
              fill="#6e6760"
              fontSize="9.5"
              fontWeight="700"
              letterSpacing="0.08em"
              fontFamily="Plus Jakarta Sans, sans-serif"
            >
              PHASE 1 · OFFLINE INDEXING (WHEN PDF UPLOADED)
            </text>

            {/* Indexing Edge: Upload -> Chunk & Embed */}
            <line
              x1="184"
              y1="54"
              x2="210"
              y2="54"
              stroke={edgeColor(isEdgeActive('upload', 'chunk_embed'))}
              strokeWidth="2"
              className={traceState.chunk_embed?.status === 'running' ? 'edge-flow' : ''}
              markerEnd={
                isEdgeActive('upload', 'chunk_embed') ? 'url(#arrow-ok)' : 'url(#arrow-idle)'
              }
            />

            <GraphNode
              id="upload"
              x={16}
              y={30}
              w={168}
              h={48}
              traceState={traceState}
              selectedId={activeInspectId}
              onSelect={setSelectedId}
            />
            <GraphNode
              id="chunk_embed"
              x={214}
              y={30}
              w={168}
              h={48}
              traceState={traceState}
              selectedId={activeInspectId}
              onSelect={setSelectedId}
            />

            {/* Connector from ChromaDB into Online Graph */}
            <line
              x1="199"
              y1="86"
              x2="199"
              y2="112"
              stroke={edgeColor(traceState.retrieve?.status && traceState.retrieve?.status !== 'idle')}
              strokeWidth="2"
              strokeDasharray="4 3"
              markerEnd={
                traceState.retrieve?.status && traceState.retrieve?.status !== 'idle'
                  ? 'url(#arrow-ok)'
                  : 'url(#arrow-idle)'
              }
            />

            {/* Zone 2 Background: Online LangGraph Corrective RAG */}
            <rect
              x="6"
              y="102"
              width="386"
              height="368"
              rx="18"
              fill="rgba(255,255,255,0.46)"
              stroke="rgba(255,74,28,0.16)"
            />
            <text
              x="18"
              y="119"
              fill="#c2330c"
              fontSize="9.5"
              fontWeight="700"
              letterSpacing="0.08em"
              fontFamily="Plus Jakarta Sans, sans-serif"
            >
              PHASE 2 · LANGGRAPH CORRECTIVE RAG STATE MACHINE
            </text>

            {/* Retrieve -> Grade */}
            <line
              x1="199"
              y1="178"
              x2="199"
              y2="198"
              stroke={edgeColor(isEdgeActive('retrieve', 'grade'))}
              strokeWidth="2"
              className={traceState.grade?.status === 'running' ? 'edge-flow' : ''}
              markerEnd={
                isEdgeActive('retrieve', 'grade') ? 'url(#arrow-ok)' : 'url(#arrow-idle)'
              }
            />

            {/* Grade -> Router */}
            <line
              x1="199"
              y1="250"
              x2="199"
              y2="270"
              stroke={edgeColor(isEdgeActive('grade', 'router'))}
              strokeWidth="2"
              markerEnd={
                isEdgeActive('grade', 'router') ? 'url(#arrow-ok)' : 'url(#arrow-idle)'
              }
            />

            {/* Router -> Generate (YES Core Path - Left) */}
            <path
              d="M 150 322 C 150 345, 102 345, 102 394"
              fill="none"
              stroke={edgeColor(isEdgeActive('router', 'generate'))}
              strokeWidth="2"
              className={traceState.generate?.status === 'running' ? 'edge-flow' : ''}
              markerEnd={
                isEdgeActive('router', 'generate') ? 'url(#arrow-ok)' : 'url(#arrow-idle)'
              }
            />
            <text
              x="76"
              y="356"
              fill="#047857"
              fontSize="9.5"
              fontWeight="700"
              fontFamily="Plus Jakarta Sans, sans-serif"
            >
              YES · Grounded
            </text>

            {/* Router -> Rewrite (NO Fallback 1 - Right) */}
            <path
              d="M 248 322 C 248 338, 294 338, 294 352"
              fill="none"
              stroke={edgeColor(traceState.rewrite?.status === 'running' || traceState.rewrite?.status === 'done', true)}
              strokeWidth="2"
              className={traceState.rewrite?.status === 'running' ? 'edge-flow' : ''}
              markerEnd={
                traceState.rewrite?.status === 'running' || traceState.rewrite?.status === 'done'
                  ? 'url(#arrow-fb)'
                  : 'url(#arrow-idle)'
              }
            />
            <text
              x="252"
              y="341"
              fill="#c2330c"
              fontSize="9.2"
              fontWeight="700"
              fontFamily="Plus Jakarta Sans, sans-serif"
            >
              NO · Retry &lt; 1
            </text>

            {/* Rewrite Loop-Back Arrow up to Retrieve! */}
            <path
              d="M 378 378 C 392 378, 392 154, 306 154"
              fill="none"
              stroke={edgeColor(traceState.rewrite?.status === 'done', true)}
              strokeWidth="1.8"
              strokeDasharray="4 4"
              className={traceState.rewrite?.status === 'running' ? 'edge-flow' : ''}
              markerEnd={
                traceState.rewrite?.status === 'done' ? 'url(#arrow-fb)' : 'url(#arrow-idle)'
              }
            />

            {/* Rewrite -> Safe Abstain (Still NO Fallback 2) */}
            <line
              x1="294"
              y1="402"
              x2="294"
              y2="416"
              stroke={edgeColor(traceState.abstain?.status === 'fallback', true)}
              strokeWidth="2"
              markerEnd={
                traceState.abstain?.status === 'fallback' ? 'url(#arrow-fb)' : 'url(#arrow-idle)'
              }
            />

            {/* Online LangGraph Nodes */}
            <GraphNode
              id="retrieve"
              x={94}
              y={130}
              w={210}
              h={48}
              traceState={traceState}
              selectedId={activeInspectId}
              onSelect={setSelectedId}
            />
            <GraphNode
              id="grade"
              x={94}
              y={202}
              w={210}
              h={48}
              traceState={traceState}
              selectedId={activeInspectId}
              onSelect={setSelectedId}
            />
            <GraphNode
              id="router"
              x={108}
              y={274}
              w={182}
              h={48}
              traceState={traceState}
              selectedId={activeInspectId}
              onSelect={setSelectedId}
            />
            <GraphNode
              id="generate"
              x={18}
              y={398}
              w={172}
              h={56}
              traceState={traceState}
              selectedId={activeInspectId}
              onSelect={setSelectedId}
            />
            <GraphNode
              id="rewrite"
              x={210}
              y={354}
              w={168}
              h={48}
              traceState={traceState}
              selectedId={activeInspectId}
              onSelect={setSelectedId}
            />
            <GraphNode
              id="abstain"
              x={210}
              y={418}
              w={168}
              h={44}
              traceState={traceState}
              selectedId={activeInspectId}
              onSelect={setSelectedId}
            />

            {/* Zone 3: LangSmith Observability Bar */}
            <line
              x1="199"
              y1="470"
              x2="199"
              y2="494"
              stroke={edgeColor(traceState.langsmith?.status === 'active' || traceState.langsmith?.status === 'done')}
              strokeWidth="1.8"
              strokeDasharray="4 4"
              markerEnd={
                traceState.langsmith?.status === 'active' || traceState.langsmith?.status === 'done'
                  ? 'url(#arrow-ok)'
                  : 'url(#arrow-idle)'
              }
            />
            <GraphNode
              id="langsmith"
              x={44}
              y={496}
              w={310}
              h={48}
              traceState={traceState}
              selectedId={activeInspectId}
              onSelect={setSelectedId}
            />
          </svg>

          {/* Plain-English Live Node Inspector Card */}
          <div className="mt-2 p-3.5 rounded-2xl bg-white/92 border border-white shadow-[0_10px_28px_rgba(29,26,24,0.06)]">
            <div className="flex items-center justify-between gap-2 mb-1.5">
              <div className="flex items-center gap-2">
                <span
                  className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                    TIER_STYLES[inspectMeta.tier]
                  }`}
                >
                  {inspectMeta.tier}
                </span>
                <span className="text-[13px] font-bold text-[#1d1a18]">
                  {inspectMeta.title}
                </span>
              </div>
              <StatusBadge status={inspectLive.status} ms={inspectLive.ms} />
            </div>

            {inspectLive.detail && (
              <div className="mb-2 px-2.5 py-1.5 rounded-xl bg-[#f4f3ee] font-mono-code text-[11px] text-[#1d1a18]">
                {inspectLive.detail}
              </div>
            )}

            <p className="text-[12px] text-[#5e5852] leading-relaxed m-0">
              {inspectMeta.simpleExplain}
            </p>

            {inspectMeta.id === 'langsmith' && (
              <a
                href="https://smith.langchain.com/"
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 mt-2 text-[11.5px] font-semibold text-[#c2330c] hover:underline"
              >
                <span>Open Live Traces in LangSmith</span>
                <ExternalLink size={12} />
              </a>
            )}
          </div>
        </div>
      ) : (
        /* Detailed Step-by-Step List View */
        <div className="flex-1 overflow-y-auto px-4 py-3.5 space-y-4">
          {phases.map((phase) => {
            const items = PIPELINE_STAGES.filter((s) => s.phase === phase)
            return (
              <div key={phase}>
                <div className="text-[10.5px] font-bold uppercase tracking-[0.1em] text-[#6e6760] mb-2 px-1">
                  {phase}
                </div>
                <div className="space-y-2">
                  {items.map((stage) => {
                    const Icon = stage.icon
                    const live = traceState[stage.id] || { status: 'idle', detail: '' }
                    const isRunning = live.status === 'running'
                    const isFallback = live.status === 'fallback'
                    const isDone = live.status === 'done' || live.status === 'active'
                    const isSkipped = live.status === 'skipped'

                    return (
                      <div
                        key={stage.id}
                        className={`p-3 rounded-2xl border transition-all duration-200 ${
                          isRunning
                            ? 'bg-white border-[#ff4a1c]/55 shadow-[0_8px_22px_rgba(255,74,28,0.14)]'
                            : isFallback
                            ? 'bg-[#fff5f2] border-[#ff4a1c]/40 shadow-xs'
                            : isDone
                            ? 'bg-white/92 border-emerald-500/30 shadow-xs'
                            : isSkipped
                            ? 'bg-white/40 border-[#1d1a18]/6 opacity-60'
                            : 'bg-white/65 border-white/90'
                        }`}
                      >
                        <div className="flex items-start justify-between gap-2">
                          <div className="flex items-center gap-2 min-w-0">
                            <div
                              className={`w-7 h-7 rounded-lg shrink-0 flex items-center justify-center ${
                                isRunning || isFallback
                                  ? 'bg-[#ff4a1c]/14 text-[#c2330c]'
                                  : isDone
                                  ? 'bg-emerald-500/12 text-emerald-700'
                                  : 'bg-[#1d1a18]/6 text-[#5e5852]'
                              }`}
                            >
                              <Icon size={14} />
                            </div>
                            <div className="text-[12.5px] font-bold text-[#1d1a18] leading-tight">
                              {stage.title}
                            </div>
                          </div>
                          <StatusBadge status={live.status} ms={live.ms} />
                        </div>

                        <p className="text-[11.5px] text-[#6e6760] m-0 mt-1.5 leading-snug">
                          {live.detail || stage.simpleExplain}
                        </p>

                        <div className="mt-2 flex items-center justify-between">
                          <span
                            className={`text-[10px] font-semibold px-2 py-0.5 rounded-full ${
                              TIER_STYLES[stage.tier]
                            }`}
                          >
                            {stage.tier} · {stage.tech}
                          </span>
                          {stage.id === 'langsmith' && (
                            <a
                              href="https://smith.langchain.com/"
                              target="_blank"
                              rel="noreferrer"
                              className="inline-flex items-center gap-1 text-[11px] font-semibold text-[#c2330c] hover:underline"
                            >
                              <span>Open LangSmith</span>
                              <ExternalLink size={11} />
                            </a>
                          )}
                        </div>
                      </div>
                    )
                  })}
                </div>
              </div>
            )
          })}
        </div>
      )}
    </aside>
  )
}
