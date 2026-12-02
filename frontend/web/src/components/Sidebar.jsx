import {
  ChevronRight,
  SquarePen,
  FileText,
  History,
  Workflow,
  Database,
  SlidersHorizontal,
  MessageSquare,
  Trash2,
} from 'lucide-react'

export default function Sidebar({
  expanded,
  onToggle,
  chats,
  activeChatId,
  onNewChat,
  onSelectChat,
  onDeleteChat,
  onOpenDocs,
  onOpenHistory,
  onToggleRagFlow,
  onToggleDbFlow,
  pipelineOpen,
  pipelineWorkflow,
  onOpenStatus,
  apiOnline,
  docCount,
}) {
  // Fixed 14px horizontal padding + 44px icon slot = exact 72px collapsed dock
  // Zero icon jump when morphing between 44px circles and full pill capsules!
  const pillTransition =
    'w-full h-11 rounded-full flex items-center overflow-hidden transition-[background-color,box-shadow,border-color,transform] duration-300 ease-[cubic-bezier(0.22,1,0.36,1)] cursor-pointer'

  const floatingGlass =
    'bg-white/75 backdrop-blur-xl border border-white/95 shadow-[0_8px_22px_rgba(29,26,24,0.06),inset_0_1px_0_#ffffff] hover:bg-white hover:-translate-y-0.5 hover:shadow-[0_12px_26px_rgba(255,74,28,0.12)] hover:border-[#ff4a1c]/30'

  const labelClass = `whitespace-nowrap text-[13.5px] pr-3 transition-all duration-300 ease-[cubic-bezier(0.22,1,0.36,1)] ${
    expanded
      ? 'opacity-100 translate-x-0 delay-75'
      : 'opacity-0 -translate-x-2 pointer-events-none'
  }`

  return (
    <div className="h-full py-3.5 pl-3.5 pr-1 flex items-stretch">
      <aside
        style={{
          transition: 'width 380ms cubic-bezier(0.22, 1, 0.36, 1)',
        }}
        className={`relative h-full shrink-0 flex flex-col justify-between select-none
          rounded-[28px] ring-1 ring-white/80 px-[14px] py-5
          backdrop-blur-3xl backdrop-saturate-150
          bg-gradient-to-b from-white/46 via-[#fff2ea]/34 to-white/40
          shadow-[0_22px_54px_rgba(29,26,24,0.09),0_4px_18px_rgba(255,92,42,0.06),inset_0_1px_1px_rgba(255,255,255,0.92)]
          ${expanded ? 'w-[254px]' : 'w-[72px]'}`}
      >
        {/* Single Floating Circular Edge Arrow (Centered Vertically, Smooth 180° Rotation) */}
        <button
          onClick={onToggle}
          aria-label={expanded ? 'Collapse sidebar' : 'Expand sidebar'}
          className="absolute -right-3.5 top-1/2 -translate-y-1/2 z-30 w-7 h-7 rounded-full flex items-center justify-center
            bg-white/94 backdrop-blur-xl ring-1 ring-white text-[#1d1a18]
            shadow-[0_6px_18px_rgba(29,26,24,0.12),inset_0_1px_0_#ffffff]
            hover:scale-110 hover:text-[#ff4a1c] hover:ring-[#ff4a1c]/40
            active:scale-95 transition-all duration-300 ease-[cubic-bezier(0.22,1,0.36,1)] cursor-pointer"
        >
          <ChevronRight
            size={15}
            strokeWidth={2.4}
            className={`transition-transform duration-350 ease-[cubic-bezier(0.22,1,0.36,1)] ${
              expanded ? 'rotate-180' : 'rotate-0'
            }`}
          />
        </button>

        {/* Top Floating Circular → Pill Navigation */}
        <div className="flex flex-col gap-2.5 mt-4 w-full">
          {/* New Chat (Primary Molten Ember) */}
          <button
            onClick={onNewChat}
            className={`${pillTransition}
              bg-gradient-to-br from-[#ff5526] to-[#ff7c50] text-white font-semibold
              border border-white/40
              shadow-[0_10px_24px_rgba(255,74,28,0.32),inset_0_1px_0_rgba(255,255,255,0.5)]
              hover:-translate-y-0.5 hover:shadow-[0_14px_28px_rgba(255,74,28,0.42)] active:scale-95`}
          >
            <span className="w-[42px] h-11 shrink-0 flex items-center justify-center">
              <SquarePen size={17} />
            </span>
            <span className={labelClass}>New Chat</span>
          </button>

          {/* Knowledge Base */}
          <button
            onClick={onOpenDocs}
            className={`${pillTransition} ${floatingGlass} text-[#1d1a18] font-medium`}
          >
            <span className="w-[42px] h-11 shrink-0 flex items-center justify-center">
              <FileText size={17} />
            </span>
            <span className={labelClass}>Knowledge Base</span>
          </button>

          {/* Query & Document History */}
          <button
            onClick={onOpenHistory}
            className={`${pillTransition} ${floatingGlass} text-[#1d1a18] font-medium`}
          >
            <span className="w-[42px] h-11 shrink-0 flex items-center justify-center">
              <History size={17} />
            </span>
            <span className={labelClass}>History</span>
          </button>

          {/* LangGraph RAG Flow */}
          <button
            onClick={onToggleRagFlow}
            className={`${pillTransition} font-medium ${
              pipelineOpen && (pipelineWorkflow === 'rag' || pipelineWorkflow === 'both')
                ? 'bg-[#1d1a18] text-white border border-white/20 shadow-[0_10px_24px_rgba(29,26,24,0.22)] hover:-translate-y-0.5'
                : `${floatingGlass} text-[#1d1a18]`
            }`}
          >
            <span className="w-[42px] h-11 shrink-0 flex items-center justify-center">
              <Workflow
                size={17}
                className={
                  pipelineOpen && (pipelineWorkflow === 'rag' || pipelineWorkflow === 'both')
                    ? 'text-[#ff7c50]'
                    : ''
                }
              />
            </span>
            <span className={labelClass}>RAG Graph</span>
          </button>

          {/* ChromaDB Storage Flow */}
          <button
            onClick={onToggleDbFlow}
            className={`${pillTransition} font-medium ${
              pipelineOpen && (pipelineWorkflow === 'db' || pipelineWorkflow === 'both')
                ? 'bg-[#1d1a18] text-white border border-white/20 shadow-[0_10px_24px_rgba(29,26,24,0.22)] hover:-translate-y-0.5'
                : `${floatingGlass} text-[#1d1a18]`
            }`}
          >
            <span className="w-[42px] h-11 shrink-0 flex items-center justify-center">
              <Database
                size={17}
                className={
                  pipelineOpen && (pipelineWorkflow === 'db' || pipelineWorkflow === 'both')
                    ? 'text-emerald-400'
                    : ''
                }
              />
            </span>
            <span className={labelClass}>ChromaDB Flow</span>
          </button>

          {/* System Status */}
          <button
            onClick={onOpenStatus}
            className={`${pillTransition} ${floatingGlass} text-[#1d1a18] font-medium`}
          >
            <span className="w-[42px] h-11 shrink-0 flex items-center justify-center">
              <SlidersHorizontal size={17} />
            </span>
            <span className={labelClass}>System Status</span>
          </button>

          {/* Recent Chats (Smooth Fade & Slide Expand) */}
          <div
            className={`mt-2 pt-3 border-t border-[#1d1a18]/8 flex flex-col gap-1.5 overflow-hidden transition-all duration-350 ease-[cubic-bezier(0.22,1,0.36,1)] ${
              expanded
                ? 'max-h-[42vh] opacity-100 translate-y-0'
                : 'max-h-0 opacity-0 -translate-y-2 border-t-transparent pointer-events-none'
            }`}
          >
            <div className="px-3 pb-1 text-[10.5px] font-bold tracking-[0.1em] uppercase text-[#6e6760] whitespace-nowrap">
              Recent Chats
            </div>
            <div className="flex flex-col gap-1.5 overflow-y-auto pr-0.5">
              {chats.map((chat) => {
                const isActive = chat.id === activeChatId
                return (
                  <div
                    key={chat.id}
                    onClick={() => onSelectChat(chat.id)}
                    className={`group flex items-center justify-between gap-2 px-3 py-2 rounded-full cursor-pointer transition-all text-[12.5px]
                      ${
                        isActive
                          ? 'bg-white/95 text-[#1d1a18] font-semibold shadow-[0_6px_16px_rgba(29,26,24,0.06)] border border-white'
                          : 'text-[#4a443f] hover:bg-white/65 border border-transparent'
                      }`}
                  >
                    <div className="flex items-center gap-2 min-w-0">
                      <MessageSquare
                        size={13.5}
                        className={
                          isActive ? 'text-[#ff4a1c] shrink-0' : 'text-[#8c847c] shrink-0'
                        }
                      />
                      <span className="truncate">{chat.title}</span>
                    </div>
                    <button
                      onClick={(e) => {
                        e.stopPropagation()
                        onDeleteChat(chat.id)
                      }}
                      aria-label="Delete chat"
                      className="w-6 h-6 rounded-full flex items-center justify-center shrink-0
                        text-[#9a928a] hover:bg-[#ff4a1c]/14 hover:text-[#c2330c]
                        opacity-65 group-hover:opacity-100 transition-all cursor-pointer"
                    >
                      <Trash2 size={13} />
                    </button>
                  </div>
                )
              })}
            </div>
          </div>
        </div>

        {/* Bottom Floating Circular → Pill API Status Indicator */}
        <button
          onClick={onOpenStatus}
          className={`${pillTransition} ${floatingGlass}`}
        >
          <span className="w-[42px] h-11 shrink-0 flex items-center justify-center">
            <span
              className={`w-2.5 h-2.5 rounded-full ${
                apiOnline
                  ? 'bg-emerald-500 shadow-[0_0_0_4px_rgba(16,185,129,0.2)]'
                  : 'bg-amber-500 shadow-[0_0_0_4px_rgba(245,158,11,0.2)]'
              }`}
            />
          </span>
          <div
            className={`flex-1 flex items-center justify-between pr-3.5 whitespace-nowrap transition-all duration-300 ease-[cubic-bezier(0.22,1,0.36,1)] ${
              expanded
                ? 'opacity-100 translate-x-0 delay-75'
                : 'opacity-0 -translate-x-2 pointer-events-none'
            }`}
          >
            <span className="text-[12.5px] font-semibold text-[#1d1a18]">
              {apiOnline ? 'API Online' : 'API Offline'}
            </span>
            <span className="text-[11.5px] font-medium text-[#6e6760]">
              {docCount} {docCount === 1 ? 'PDF' : 'PDFs'}
            </span>
          </div>
        </button>
      </aside>
    </div>
  )
}
