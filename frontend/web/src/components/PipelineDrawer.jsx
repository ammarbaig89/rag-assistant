import { useState } from 'react'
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
} from 'lucide-react'

export const PIPELINE_STAGES = [
  // Phase A: Offline Indexing (Ingestion)
  {
    id: 'upload',
    phase: 'Indexing (Offline)',
    tier: 'Core',
    title: '1. PDF Upload & SHA-256 Deduplication',
    subtitle: 'Validates PDF, hashes bytes, skips re-embedding if already indexed',
    icon: FileUp,
  },
  {
    id: 'chunk_embed',
    phase: 'Indexing (Offline)',
    tier: 'Core',
    title: '2. Chunking & Gemini Embeddings',
    subtitle: 'PyPDFLoader → 1000-char chunks → gemini-embedding-001 (3072-dim)',
    icon: Database,
  },
  // Phase B: Online Corrective RAG Query
  {
    id: 'retrieve',
    phase: 'Query & Corrective RAG (Online)',
    tier: 'Core',
    title: '3. Semantic Vector Retrieval',
    subtitle: 'ChromaDB similarity search (top k=6 candidate chunks)',
    icon: Search,
  },
  {
    id: 'grade',
    phase: 'Query & Corrective RAG (Online)',
    tier: 'Secondary',
    title: '4. Structured Batch Relevance Grader',
    subtitle: '1 single Gemini 3.5 Flash Lite call filters irrelevant chunks',
    icon: ShieldCheck,
  },
  {
    id: 'router',
    phase: 'Query & Corrective RAG (Online)',
    tier: 'Secondary',
    title: '5. LangGraph Conditional Router',
    subtitle: 'Decides: Generate directly OR trigger Fallback 1 (Rewrite)',
    icon: GitBranch,
  },
  {
    id: 'rewrite',
    phase: 'Query & Corrective RAG (Online)',
    tier: 'Fallback 1',
    title: '6. Query Rewrite & Re-Retrieve',
    subtitle: 'Reformulates missed query once (capped by retry_count < 1)',
    icon: RefreshCw,
  },
  {
    id: 'abstain',
    phase: 'Query & Corrective RAG (Online)',
    tier: 'Fallback 2',
    title: '7. Fast-Path Abstention Guard',
    subtitle: 'If 0 relevant chunks remain, abstains immediately (0 LLM tokens)',
    icon: AlertOctagon,
  },
  {
    id: 'generate',
    phase: 'Query & Corrective RAG (Online)',
    tier: 'Core',
    title: '8. Grounded SSE Token Generation',
    subtitle: 'Prompt-injection hardened Gemini stream → live React tokens + citations',
    icon: Sparkles,
  },
  // Phase C: Observability
  {
    id: 'langsmith',
    phase: 'Observability & Evaluation',
    tier: 'Observability',
    title: '9. LangSmith Tracing & Evals',
    subtitle: 'Captures inputs, chunks, grader verdicts, TTFT, and token usage',
    icon: Activity,
  },
]

const TIER_STYLES = {
  Core: 'bg-[#1d1a18]/7 text-[#1d1a18]',
  Secondary: 'bg-amber-500/12 text-amber-800',
  'Fallback 1': 'bg-[#ff4a1c]/12 text-[#c2330c]',
  'Fallback 2': 'bg-rose-500/12 text-rose-800',
  Observability: 'bg-emerald-500/12 text-emerald-800',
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

export default function PipelineDrawer({
  open,
  onClose,
  traceState,
  onRunSimulation,
  onResetTrace,
  simulating,
}) {
  const [scenario, setScenario] = useState('happy')

  if (!open) return null

  const phases = [
    'Indexing (Offline)',
    'Query & Corrective RAG (Online)',
    'Observability & Evaluation',
  ]

  return (
    <aside
      className="h-full w-[390px] shrink-0 flex flex-col border-l border-white/90
        backdrop-blur-2xl bg-gradient-to-b from-white/78 via-[#f9f8f4]/68 to-[#fff7f2]/72
        shadow-[-10px_0_36px_rgba(29,26,24,0.06)] animate-fade-up z-20"
    >
      {/* Header */}
      <div className="px-4 py-3.5 border-b border-[#1d1a18]/8 flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <Activity size={16} className="text-[#ff4a1c]" />
            <h2 className="text-[14.5px] font-bold text-[#1d1a18] m-0">
              Live RAG Pipeline Flow
            </h2>
          </div>
          <p className="text-[11.5px] text-[#6e6760] m-0 mt-0.5">
            Async step-by-step trace while you inspect PDF results
          </p>
        </div>
        <button
          onClick={onClose}
          className="w-8 h-8 rounded-full flex items-center justify-center hover:bg-[#1d1a18]/8 text-[#6e6760] cursor-pointer"
        >
          <X size={16} />
        </button>
      </div>

      {/* Interactive Simulator Controls */}
      <div className="px-4 py-3 border-b border-[#1d1a18]/8 bg-white/45 flex flex-col gap-2">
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
            className="flex-1 py-2 px-3 rounded-xl text-[12.5px] font-semibold text-white
              bg-gradient-to-r from-[#ff5526] to-[#ff7c50] shadow-[0_6px_16px_rgba(255,74,28,0.26)]
              hover:brightness-105 disabled:opacity-50 flex items-center justify-center gap-1.5 cursor-pointer"
          >
            <Play size={13} fill="currentColor" />
            <span>{simulating ? 'Simulating Async Flow…' : 'Simulate Step-by-Step'}</span>
          </button>
          <button
            onClick={onResetTrace}
            disabled={simulating}
            className="p-2 rounded-xl bg-white/85 border border-[#1d1a18]/8 text-[#5e5852] hover:text-[#1d1a18] cursor-pointer"
          >
            <RotateCcw size={14} />
          </button>
        </div>
      </div>

      {/* Pipeline Steps List */}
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
                          ? 'bg-white border-[#ff4a1c]/55 shadow-[0_8px_22px_rgba(255,74,28,0.14)] scale-[1.01]'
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
                          <div className="min-w-0">
                            <div className="text-[12.5px] font-bold text-[#1d1a18] leading-tight">
                              {stage.title}
                            </div>
                          </div>
                        </div>
                        <StatusBadge status={live.status} ms={live.ms} />
                      </div>

                      <p className="text-[11.5px] text-[#6e6760] m-0 mt-1.5 leading-snug">
                        {live.detail || stage.subtitle}
                      </p>

                      <div className="mt-2 flex items-center justify-between">
                        <span
                          className={`text-[10px] font-semibold px-2 py-0.5 rounded-full ${
                            TIER_STYLES[stage.tier]
                          }`}
                        >
                          {stage.tier}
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
    </aside>
  )
}
