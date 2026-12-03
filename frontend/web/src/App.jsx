import { useEffect, useRef, useState } from 'react'
import { FileText, Scale, Search, FlaskConical } from 'lucide-react'
import Sidebar from './components/Sidebar'
import CrystalOrb from './components/CrystalOrb'
import MessageBubble from './components/MessageBubble'
import Composer from './components/Composer'
import PipelineDrawer from './components/PipelineDrawer'
import AmbientGlassBackdrop from './components/AmbientGlassBackdrop'
import { KnowledgeBaseModal, HistoryModal, StatusModal } from './components/Modals'

const API = 'http://127.0.0.1:8000'
const HISTORY_KEY = 'rag_query_history_v1'

const SUGGESTIONS = [
  {
    label: 'Summarize PDF',
    icon: FileText,
    prompt: 'Summarize the key points from the uploaded documents.',
  },
  {
    label: 'Key Policies',
    icon: Scale,
    prompt: 'What are the main policies, rules, or requirements mentioned?',
  },
  {
    label: 'Extract Facts',
    icon: Search,
    prompt: 'List the most important dates, numbers, and facts from the documents.',
  },
  {
    label: 'Test Abstention',
    icon: FlaskConical,
    prompt: 'What is the secret Mars colony launch date?',
  },
]

const makeId = () => Math.random().toString(36).slice(2, 10)
const nowTime = () =>
  new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })

export default function App() {
  const [sidebarExpanded, setSidebarExpanded] = useState(false)
  const [chats, setChats] = useState([{ id: makeId(), title: 'New Chat', messages: [] }])
  const [activeChatId, setActiveChatId] = useState(() => chats[0].id)

  const [input, setInput] = useState('')
  const [attachedFiles, setAttachedFiles] = useState([])
  const [mentionedDocs, setMentionedDocs] = useState([])
  const [isStreaming, setIsStreaming] = useState(false)

  const [apiOnline, setApiOnline] = useState(false)
  const [docs, setDocs] = useState([])
  const [modal, setModal] = useState(null) // 'docs' | 'history' | 'status' | null
  const [pipelineOpen, setPipelineOpen] = useState(false)
  const [pipelineWorkflow, setPipelineWorkflow] = useState('rag') // 'rag' | 'db'
  const [traceState, setTraceState] = useState({})
  const [simulating, setSimulating] = useState(false)
  const [uploadPromptBanner, setUploadPromptBanner] = useState(false)
  const [pendingCannedPrompt, setPendingCannedPrompt] = useState(null)
  const [uploadingModal, setUploadingModal] = useState(false)
  const [toast, setToast] = useState(null)
  const [history, setHistory] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem(HISTORY_KEY) || '[]')
    } catch {
      return []
    }
  })

  useEffect(() => {
    try {
      localStorage.setItem(HISTORY_KEY, JSON.stringify(history.slice(0, 60)))
    } catch {
      // ignore storage quota errors
    }
  }, [history])

  const bottomRef = useRef(null)

  const activeChat = chats.find((c) => c.id === activeChatId) || chats[0]
  const isEmpty = activeChat.messages.length === 0

  const showToast = (text) => {
    setToast(text)
    setTimeout(() => setToast((cur) => (cur === text ? null : cur)), 3200)
  }

  const refreshBackendState = async () => {
    try {
      const h = await fetch(`${API}/health`)
      const ok = h.ok
      setApiOnline(ok)
      if (ok) {
        const d = await fetch(`${API}/documents`)
        if (d.ok) {
          const data = await d.json()
          setDocs(data.documents || [])
        }
      }
    } catch {
      setApiOnline(false)
    }
  }

  useEffect(() => {
    refreshBackendState()
    const timer = setInterval(refreshBackendState, 15000)
    return () => clearInterval(timer)
  }, [])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [activeChat.messages])

  const updateTrace = (step, patch) => {
    setTraceState((prev) => ({
      ...prev,
      [step]: { ...(prev[step] || {}), ...patch },
    }))
  }

  const runSimulation = async (scenario = 'happy') => {
    if (simulating) return
    setSimulating(true)
    setTraceState({})
    const wait = (ms) => new Promise((r) => setTimeout(r, ms))

    try {
      updateTrace('langsmith', { status: 'active', detail: 'Tracing run in LangSmith (langgraph-rag-learning)' })
      updateTrace('upload', { status: 'running', detail: 'Validating PDF & computing SHA-256 hash…' })
      await wait(550)
      updateTrace('upload', { status: 'done', ms: 18, detail: 'Valid PDF · Unique SHA-256 hash (no duplicate)' })

      updateTrace('chunk_embed', { status: 'running', detail: 'PyPDFLoader → 1000-char chunks → gemini-embedding-001…' })
      await wait(700)
      updateTrace('chunk_embed', { status: 'done', ms: 420, detail: 'Indexed 12 chunks (3072-dim vectors) into ChromaDB' })

      updateTrace('retrieve', { status: 'running', detail: 'Embedding query & searching ChromaDB (top k=6)…' })
      await wait(600)
      updateTrace('retrieve', { status: 'done', ms: 145, detail: 'Retrieved 6 candidate chunks from ChromaDB' })

      updateTrace('grade', { status: 'running', detail: '1 single structured batch call (gemini-3.5-flash-lite)…' })
      await wait(700)

      if (scenario === 'happy') {
        updateTrace('grade', { status: 'done', ms: 510, detail: 'Kept 4/6 relevant chunks (2 noise chunks filtered)' })
        updateTrace('router', { status: 'done', detail: 'Relevant evidence found (4 chunks) → route to Generate' })
        updateTrace('rewrite', { status: 'skipped', detail: 'Not needed (first retrieval passed relevance gate)' })
        updateTrace('abstain', { status: 'skipped', detail: 'Evidence verified — abstention not triggered' })
        await wait(450)
        updateTrace('generate', { status: 'running', detail: 'Streaming grounded answer tokens via SSE…' })
        await wait(800)
        updateTrace('generate', { status: 'done', ms: 890, detail: 'Streamed via SSE · TTFT 280ms · Verified citations' })
      } else if (scenario === 'rewrite') {
        updateTrace('grade', { status: 'done', ms: 490, detail: 'Kept 0/6 relevant chunks on initial query' })
        updateTrace('router', { status: 'fallback', detail: '0 relevant chunks & retry_count < 1 → Fallback 1 (Rewrite)' })
        await wait(500)
        updateTrace('rewrite', { status: 'running', detail: 'Rewriting query to improve semantic match…' })
        await wait(650)
        updateTrace('rewrite', { status: 'done', ms: 410, detail: 'Rewritten query → re-retrieved 3/6 relevant chunks' })
        updateTrace('abstain', { status: 'skipped', detail: 'Evidence recovered after rewrite' })
        await wait(450)
        updateTrace('generate', { status: 'running', detail: 'Streaming grounded answer from recovered chunks…' })
        await wait(800)
        updateTrace('generate', { status: 'done', ms: 920, detail: 'Streamed via SSE · TTFT 310ms · Recovered via Fallback 1' })
      } else {
        updateTrace('grade', { status: 'done', ms: 480, detail: 'Kept 0/6 relevant chunks' })
        updateTrace('router', { status: 'fallback', detail: '0 relevant chunks → Fallback 1 (Rewrite & Retry)' })
        await wait(500)
        updateTrace('rewrite', { status: 'running', detail: 'Rewriting query & re-searching ChromaDB…' })
        await wait(650)
        updateTrace('rewrite', { status: 'done', ms: 430, detail: 'Retry still returned 0 relevant chunks' })
        await wait(450)
        updateTrace('abstain', { status: 'fallback', ms: 0, detail: 'Fast-Path Abstention triggered (0 LLM generation tokens used)' })
        updateTrace('generate', { status: 'skipped', detail: 'Skipped generation to prevent hallucination' })
      }

      updateTrace('langsmith', { status: 'done', detail: 'Complete trace & latencies recorded in LangSmith' })
    } finally {
      setSimulating(false)
    }
  }

  const uploadPdfFile = async (file) => {
    const t0 = performance.now()
    updateTrace('upload', { status: 'running', detail: `Validating ${file.name} & checking SHA-256 hash…` })
    updateTrace('chunk_embed', { status: 'running', detail: 'Chunking pages & embedding with gemini-embedding-001…' })

    const formData = new FormData()
    formData.append('file', file)
    const resp = await fetch(`${API}/ingest`, { method: 'POST', body: formData })
    if (!resp.ok) {
      const errText = await resp.text()
      updateTrace('upload', { status: 'fallback', detail: `Upload failed: ${errText}` })
      throw new Error(errText || 'Upload failed')
    }
    const data = await resp.json()
    const elapsed = Math.round(performance.now() - t0)
    updateTrace('upload', { status: 'done', ms: Math.min(elapsed, 40), detail: `Verified ${file.name} (SHA-256 dedupe active)` })
    updateTrace('chunk_embed', { status: 'done', ms: elapsed, detail: `Indexed ${data.chunks_indexed} chunks into ChromaDB` })
    return data
  }

  const handleModalUpload = async (files) => {
    setUploadingModal(true)
    const uploadedNames = []
    try {
      for (const file of files) {
        const res = await uploadPdfFile(file)
        uploadedNames.push(file.name)
        showToast(`Indexed ${res.chunks_indexed} chunks from ${file.name}`)
      }
      await refreshBackendState()

      // If user had clicked a canned prompt when no PDF was uploaded, run it immediately!
      if (pendingCannedPrompt && uploadedNames.length > 0) {
        const queued = pendingCannedPrompt
        setPendingCannedPrompt(null)
        setUploadPromptBanner(false)
        setModal(null)
        setTimeout(() => handleSend(queued, uploadedNames), 50)
      }
    } catch (err) {
      showToast(`Upload failed: ${err.message}`)
    } finally {
      setUploadingModal(false)
    }
  }

  const handleDeleteDoc = async (source) => {
    try {
      const resp = await fetch(`${API}/documents/${encodeURIComponent(source)}`, {
        method: 'DELETE',
      })
      if (resp.ok) {
        showToast(`Removed ${source}`)
        await refreshBackendState()
      }
    } catch (err) {
      showToast(`Delete failed: ${err.message}`)
    }
  }

  const handleNewChat = () => {
    const fresh = { id: makeId(), title: 'New Chat', messages: [] }
    setChats((prev) => [fresh, ...prev])
    setActiveChatId(fresh.id)
    setMentionedDocs([])
    setAttachedFiles([])
    setInput('')
  }

  // Selecting a PDF via @ mention (or from Knowledge Base) starts a fresh focused chat if current chat has messages
  const handleSelectMentionDoc = (sourceName) => {
    if (activeChat.messages.length > 0) {
      const fresh = { id: makeId(), title: `@${sourceName.slice(0, 24)}`, messages: [] }
      setChats((prev) => [fresh, ...prev])
      setActiveChatId(fresh.id)
      setMentionedDocs([sourceName])
      showToast(`Started new chat focused on @${sourceName}`)
      return
    }
    setMentionedDocs((prev) => (prev.includes(sourceName) ? prev : [...prev, sourceName]))
  }

  const handleDeleteChat = (id) => {
    if (activeChatId === id || chats.length <= 1) {
      setMentionedDocs([])
      setAttachedFiles([])
      setInput('')
    }
    setChats((prev) => {
      const next = prev.filter((c) => c.id !== id)
      if (next.length === 0) {
        const fresh = { id: makeId(), title: 'New Chat', messages: [] }
        setActiveChatId(fresh.id)
        return [fresh]
      }
      if (activeChatId === id) setActiveChatId(next[0].id)
      return next
    })
  }

  // Unified send: works for BOTH typed messages AND canned suggestion pills,
  // submitting any attached PDFs together and clearing the composer immediately!
  const handleSend = async (overrideText = null, preUploadedNames = []) => {
    if (isStreaming) return

    const filesToSend = [...attachedFiles]
    const mentionedToSend = [...mentionedDocs]
    const rawText = (overrideText !== null ? overrideText : input).trim()
    const questionText =
      rawText ||
      (filesToSend.length || mentionedToSend.length
        ? 'Summarize the key points from the selected document.'
        : '')

    if (!questionText) return

    // Clear composer immediately just like ChatGPT / Gemini!
    setInput('')
    setAttachedFiles([])
    setIsStreaming(true)

    const chatId = activeChat.id
    const botMsgId = makeId()
    const attachmentNames = Array.from(
      new Set([...preUploadedNames, ...filesToSend.map((f) => f.name), ...mentionedToSend])
    )
    const scopedSources =
      mentionedToSend.length > 0
        ? mentionedToSend
        : filesToSend.length > 0
        ? filesToSend.map((f) => f.name)
        : preUploadedNames.length > 0
        ? preUploadedNames
        : null

    const userMsg = {
      id: makeId(),
      role: 'user',
      content: questionText,
      attachments: attachmentNames,
      time: nowTime(),
    }

    const botPlaceholder = {
      id: botMsgId,
      role: 'assistant',
      content: '',
      status: filesToSend.length ? `Indexing ${filesToSend[0].name}…` : 'Connecting…',
      sources: [],
      streaming: true,
      time: nowTime(),
    }

    setChats((prev) =>
      prev.map((c) => {
        if (c.id !== chatId) return c
        const nextTitle =
          c.title === 'New Chat'
            ? questionText.slice(0, 30) + (questionText.length > 30 ? '…' : '')
            : c.title
        return { ...c, title: nextTitle, messages: [...c.messages, userMsg, botPlaceholder] }
      })
    )

    const updateBot = (patch) => {
      setChats((prev) =>
        prev.map((c) => {
          if (c.id !== chatId) return c
          return {
            ...c,
            messages: c.messages.map((m) => (m.id === botMsgId ? { ...m, ...patch } : m)),
          }
        })
      )
    }

    try {
      // 1. Ingest attached PDFs first
      for (const file of filesToSend) {
        updateBot({ status: `Indexing ${file.name}…` })
        const res = await uploadPdfFile(file)
        showToast(`Indexed ${res.chunks_indexed} chunks from ${file.name}`)
      }
      if (filesToSend.length) await refreshBackendState()

      // Reset query stages for live SSE telemetry (keep indexing stages if a PDF was just uploaded)
      setTraceState((prev) => ({
        upload: prev.upload,
        chunk_embed: prev.chunk_embed,
      }))

      // 2. Stream answer live via Fetch SSE (scoped to @mentioned or just-attached PDFs if any)
      updateBot({ status: 'Searching documents…' })
      const resp = await fetch(`${API}/chat/stream`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: questionText, sources: scopedSources }),
      })

      if (!resp.ok || !resp.body) {
        throw new Error(await resp.text())
      }

      const reader = resp.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''
      let accumulated = ''
      let collectedSources = []

      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        buffer += decoder.decode(value, { stream: true })
        const parts = buffer.split('\n\n')
        buffer = parts.pop() || ''

        for (const chunk of parts) {
          const line = chunk.trim()
          if (!line.startsWith('data: ')) continue
          const evt = JSON.parse(line.slice(6))
          if (evt.type === 'trace') {
            updateTrace(evt.step, {
              status: evt.status,
              ms: evt.ms,
              detail: evt.detail,
            })
          } else if (evt.type === 'run_info') {
            updateBot({
              runId: evt.run_id || null,
              traceUrl: evt.trace_url || null,
            })
          } else if (evt.type === 'status') {
            updateBot({ status: evt.message })
          } else if (evt.type === 'sources') {
            collectedSources = evt.sources || []
          } else if (evt.type === 'token') {
            accumulated += evt.text || ''
            updateBot({ content: accumulated, status: '' })
          } else if (evt.type === 'error') {
            accumulated += `\n\nError: ${evt.message}`
            updateBot({ content: accumulated })
          }
        }
      }

      updateBot({
        content: accumulated.trim() || 'No response generated.',
        sources: collectedSources,
        streaming: false,
        time: nowTime(),
      })

      // Record query + specific documents queried in persistent History
      const queriedDocs = Array.from(
        new Set([
          ...attachmentNames,
          ...collectedSources.map((s) => s.source).filter(Boolean),
        ])
      )
      setHistory((prev) => [
        {
          id: makeId(),
          chatId,
          question: questionText,
          documents: queriedDocs,
          timestamp: nowTime(),
        },
        ...prev,
      ])
    } catch (err) {
      updateBot({
        content: `Could not complete request: ${err.message}`,
        streaming: false,
        time: nowTime(),
      })
    } finally {
      setIsStreaming(false)
    }
  }

  const handleSubmitFeedback = async (chatId, msgId, runId, score) => {
    if (!runId) return
    try {
      const resp = await fetch(`${API}/feedback`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ run_id: runId, score, key: 'user_feedback' }),
      })
      if (!resp.ok) {
        throw new Error(await resp.text())
      }
      setChats((prev) =>
        prev.map((c) =>
          c.id !== chatId
            ? c
            : {
                ...c,
                messages: c.messages.map((m) =>
                  m.id === msgId ? { ...m, feedbackScore: score } : m
                ),
              }
        )
      )
      showToast(score >= 0.5 ? 'Positive feedback logged to LangSmith' : 'Negative feedback logged to LangSmith')
    } catch (err) {
      showToast(`Could not log feedback: ${err.message}`)
    }
  }

  return (
    <div className="relative flex h-screen w-screen overflow-hidden">
      {/* Floating spatial frosted-glass background + studio grid + fine matte-stone grain */}
      <AmbientGlassBackdrop dimmed={!isEmpty} />
      <div className="studio-grid fixed inset-0 pointer-events-none z-0" />
      <div className="stone-grain fixed inset-0 pointer-events-none z-0" />

      {/* 60fps Expandable Glassmorphism Sidebar */}
      <div className="relative z-20 h-full">
        <Sidebar
          expanded={sidebarExpanded}
          onToggle={() => setSidebarExpanded((v) => !v)}
          chats={chats}
          activeChatId={activeChat.id}
          onNewChat={handleNewChat}
          onSelectChat={setActiveChatId}
          onDeleteChat={handleDeleteChat}
          onOpenDocs={() => {
            setUploadPromptBanner(false)
            setPendingCannedPrompt(null)
            setModal('docs')
          }}
          onOpenHistory={() => setModal('history')}
          onSelectWorkflow={(wf) => {
            if (pipelineOpen && pipelineWorkflow === wf) {
              setPipelineOpen(false)
            } else {
              setPipelineWorkflow(wf)
              setPipelineOpen(true)
            }
          }}
          pipelineOpen={pipelineOpen}
          pipelineWorkflow={pipelineWorkflow}
          onOpenStatus={() => setModal('status')}
          apiOnline={apiOnline}
          docCount={docs.length}
        />
      </div>

      {/* Main Chat Workspace */}
      <main className="relative z-10 flex-1 flex flex-col h-full min-w-0">
        {isEmpty ? (
          /* Zero-Scroll Centered Hero Stage */
          <div className="flex-1 flex flex-col items-center justify-center px-6 overflow-hidden">
            <h1 className="text-center text-[2.55rem] leading-[1.12] tracking-[-0.025em] mb-0 animate-fade-up">
              <span className="text-[#aba39b] font-medium">Ask Your</span>{' '}
              <span className="font-editorial italic font-normal text-[2.95rem] text-[#1d1a18]">
                Documents
              </span>
              <br />
              <span className="text-[#aba39b] font-medium">Get</span>{' '}
              <span className="font-editorial italic font-normal text-[2.95rem] text-[#1d1a18]">
                Verified Answers
              </span>
            </h1>

            <div className="w-full max-w-[520px] -my-1">
              <CrystalOrb />
            </div>

            {/* 4 Frosted Suggestion Pills (Submit attached PDFs too!) */}
            <div className="flex flex-wrap items-center justify-center gap-2.5 mb-4 max-w-[700px]">
              {SUGGESTIONS.map((item) => {
                const Icon = item.icon
                return (
                  <button
                    key={item.label}
                    onClick={() => {
                      if (docs.length === 0 && attachedFiles.length === 0) {
                        setPendingCannedPrompt(item.prompt)
                        setUploadPromptBanner(true)
                        setModal('docs')
                        showToast('Please upload a PDF document first')
                        return
                      }
                      handleSend(item.prompt)
                    }}
                    disabled={isStreaming}
                    className="inline-flex items-center gap-2 px-3.5 py-2 rounded-full
                      bg-white/84 hover:bg-white border border-white
                      shadow-[0_3px_12px_rgba(29,26,24,0.05),inset_0_1px_0_#ffffff]
                      hover:border-[#ff4a1c]/35 hover:-translate-y-0.5 hover:shadow-[0_8px_18px_rgba(255,74,28,0.12)]
                      text-[12.5px] font-medium text-[#1d1a18] transition-all cursor-pointer"
                  >
                    <Icon size={14} className="text-[#ff4a1c]" />
                    <span>{item.label}</span>
                  </button>
                )
              })}
            </div>

            <Composer
              value={input}
              onChange={setInput}
              attachedFiles={attachedFiles}
              onAddFiles={(files) => setAttachedFiles((prev) => [...prev, ...files])}
              onRemoveFile={(idx) =>
                setAttachedFiles((prev) => prev.filter((_, i) => i !== idx))
              }
              kbDocs={docs}
              mentionedDocs={mentionedDocs}
              onSelectMention={handleSelectMentionDoc}
              onRemoveMention={(src) =>
                setMentionedDocs((prev) => prev.filter((s) => s !== src))
              }
              onSend={() => handleSend()}
              disabled={isStreaming}
            />
          </div>
        ) : (
          /* Scrollable Active Conversation + Pinned Bottom Composer */
          <>
            <div className="flex-1 overflow-y-auto chat-scroll-mask px-6 pt-8 pb-12">
              <div className="max-w-[740px] mx-auto">
                {activeChat.messages.map((msg, idx) => {
                  const prevUser =
                    msg.role === 'assistant' && idx > 0
                      ? activeChat.messages[idx - 1]
                      : null
                  return (
                    <MessageBubble
                      key={msg.id}
                      message={msg}
                      onRegenerate={
                        prevUser && !isStreaming
                          ? () => handleSend(prevUser.content)
                          : undefined
                      }
                      onFeedback={
                        msg.runId
                          ? (score) => handleSubmitFeedback(activeChat.id, msg.id, msg.runId, score)
                          : undefined
                      }
                    />
                  )
                })}
                <div ref={bottomRef} />
              </div>
            </div>

            <div className="shrink-0 px-6 pb-5 pt-2">
              <Composer
                value={input}
                onChange={setInput}
                attachedFiles={attachedFiles}
                onAddFiles={(files) => setAttachedFiles((prev) => [...prev, ...files])}
                onRemoveFile={(idx) =>
                  setAttachedFiles((prev) => prev.filter((_, i) => i !== idx))
                }
                kbDocs={docs}
                mentionedDocs={mentionedDocs}
                onSelectMention={handleSelectMentionDoc}
                onRemoveMention={(src) =>
                  setMentionedDocs((prev) => prev.filter((s) => s !== src))
                }
                onSend={() => handleSend()}
                disabled={isStreaming}
              />
            </div>
          </>
        )}
      </main>

      {/* Asynchronous Side-by-Side Live RAG Pipeline & Simulator Drawer */}
      <PipelineDrawer
        open={pipelineOpen}
        onClose={() => setPipelineOpen(false)}
        workflow={pipelineWorkflow}
        onChangeWorkflow={setPipelineWorkflow}
        docs={docs}
        traceState={traceState}
        onRunSimulation={runSimulation}
        onResetTrace={() => setTraceState({})}
        simulating={simulating}
      />

      {/* Subtle Toast Notification */}
      {toast && (
        <div
          className="fixed top-5 right-6 z-50 px-4 py-2.5 rounded-2xl
            bg-[#1d1a18] text-[#faf9f6] text-[13px] font-medium
            shadow-[0_12px_32px_rgba(29,26,24,0.22)] animate-fade-up"
        >
          {toast}
        </div>
      )}

      {/* Modals */}
      {modal === 'docs' && (
        <KnowledgeBaseModal
          docs={docs}
          onUpload={handleModalUpload}
          onDelete={handleDeleteDoc}
          onChatWithDoc={(src) => {
            setModal(null)
            handleSelectMentionDoc(src)
          }}
          uploading={uploadingModal}
          promptBanner={uploadPromptBanner}
          onClose={() => {
            setModal(null)
            setUploadPromptBanner(false)
            setPendingCannedPrompt(null)
          }}
        />
      )}
      {modal === 'history' && (
        <HistoryModal
          history={history}
          onSelectEntry={(entry) => {
            setModal(null)
            const exists = chats.some((c) => c.id === entry.chatId)
            if (exists) {
              setActiveChatId(entry.chatId)
            } else {
              handleSend(entry.question)
            }
          }}
          onClearHistory={() => setHistory([])}
          onClose={() => setModal(null)}
        />
      )}
      {modal === 'status' && (
        <StatusModal
          apiOnline={apiOnline}
          docs={docs}
          chatCount={chats.length}
          onClose={() => setModal(null)}
        />
      )}
    </div>
  )
}
