import {
  ChevronLeft,
  ChevronRight,
  SquarePen,
  FileText,
  History,
  Activity,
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
  onTogglePipeline,
  pipelineOpen,
  onOpenStatus,
  apiOnline,
  docCount,
}) {
  const navBase = expanded
    ? 'w-full h-11 px-3.5 gap-3 justify-start rounded-full'
    : 'w-11 h-11 justify-center rounded-full'

  const floatingGlass =
    'bg-white/75 backdrop-blur-xl border border-white/95 shadow-[0_8px_22px_rgba(29,26,24,0.06),inset_0_1px_0_#ffffff] hover:bg-white hover:-translate-y-0.5 hover:shadow-[0_12px_26px_rgba(255,74,28,0.12)] hover:border-[#ff4a1c]/30'

  return (
    <div className="h-full py-3.5 pl-3.5 pr-1 flex items-stretch">
      <aside
        className={`relative h-full shrink-0 flex flex-col justify-between transition-[width] duration-300 ease-out select-none
          rounded-[28px] ring-1 ring-white/80
          backdrop-blur-3xl backdrop-saturate-150
          bg-gradient-to-b from-white/46 via-[#fff2ea]/34 to-white/40
          shadow-[0_22px_54px_rgba(29,26,24,0.09),0_4px_18px_rgba(255,92,42,0.06),inset_0_1px_1px_rgba(255,255,255,0.92)]
          ${expanded ? 'w-[254px] px-3.5 py-5' : 'w-[72px] px-2 py-5 items-center'}`}
      >
        {/* Single Floating Circular Edge Arrow for Expand / Collapse */}
        <button
          onClick={onToggle}
          aria-label={expanded ? 'Collapse sidebar' : 'Expand sidebar'}
          className="absolute -right-3.5 top-6 z-30 w-7 h-7 rounded-full flex items-center justify-center
            bg-white/92 backdrop-blur-xl ring-1 ring-white text-[#1d1a18]
            shadow-[0_6px_18px_rgba(29,26,24,0.12),inset_0_1px_0_#ffffff]
            hover:scale-110 hover:text-[#ff4a1c] hover:ring-[#ff4a1c]/40
            active:scale-95 transition-all duration-200 cursor-pointer"
        >
          {expanded ? <ChevronLeft size={15} strokeWidth={2.4} /> : <ChevronRight size={15} strokeWidth={2.4} />}
        </button>

      {/* Top Floating Circular / Pill Navigation */}
      <div className={`flex flex-col gap-2.5 mt-4 ${expanded ? 'w-full' : 'items-center'}`}>
        {/* New Chat (Primary Molten Ember Floating Orb/Pill) */}
        <button
          onClick={onNewChat}
          className={`${navBase} flex items-center transition-all duration-200 cursor-pointer
            bg-gradient-to-br from-[#ff5526] to-[#ff7c50] text-white font-semibold
            border border-white/40
            shadow-[0_10px_24px_rgba(255,74,28,0.32),inset_0_1px_0_rgba(255,255,255,0.5)]
            hover:-translate-y-0.5 hover:shadow-[0_14px_28px_rgba(255,74,28,0.42)] active:scale-95`}
        >
          <SquarePen size={17} />
          {expanded && <span className="text-[13.5px]">New Chat</span>}
        </button>

        {/* Knowledge Base */}
        <button
          onClick={onOpenDocs}
          className={`${navBase} ${floatingGlass} flex items-center text-[#1d1a18] transition-all duration-200 cursor-pointer`}
        >
          <FileText size={17} />
          {expanded && <span className="text-[13.5px] font-medium">Knowledge Base</span>}
        </button>

        {/* Query & Document History */}
        <button
          onClick={onOpenHistory}
          className={`${navBase} ${floatingGlass} flex items-center text-[#1d1a18] transition-all duration-200 cursor-pointer`}
        >
          <History size={17} />
          {expanded && <span className="text-[13.5px] font-medium">History</span>}
        </button>

        {/* Live RAG Pipeline Flow */}
        <button
          onClick={onTogglePipeline}
          className={`${navBase} flex items-center transition-all duration-200 cursor-pointer ${
            pipelineOpen
              ? 'bg-[#1d1a18] text-white border border-white/20 shadow-[0_10px_24px_rgba(29,26,24,0.22)] hover:-translate-y-0.5'
              : `${floatingGlass} text-[#1d1a18]`
          }`}
        >
          <Activity size={17} className={pipelineOpen ? 'text-[#ff7c50]' : ''} />
          {expanded && <span className="text-[13.5px] font-medium">Pipeline Flow</span>}
        </button>

        {/* System Status */}
        <button
          onClick={onOpenStatus}
          className={`${navBase} ${floatingGlass} flex items-center text-[#1d1a18] transition-all duration-200 cursor-pointer`}
        >
          <SlidersHorizontal size={17} />
          {expanded && <span className="text-[13.5px] font-medium">System Status</span>}
        </button>

        {/* Recent Chats with Single-Chat Delete */}
        {expanded && (
          <div className="mt-3 pt-3 border-t border-[#1d1a18]/8 flex flex-col gap-1.5 overflow-y-auto max-h-[42vh]">
            <div className="px-3 pb-1 text-[10.5px] font-bold tracking-[0.1em] uppercase text-[#6e6760]">
              Recent Chats
            </div>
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
                      className={isActive ? 'text-[#ff4a1c] shrink-0' : 'text-[#8c847c] shrink-0'}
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
        )}
      </div>

      {/* Bottom Floating Circular / Pill API Status Indicator */}
      <button
        onClick={onOpenStatus}
        className={`${navBase} ${floatingGlass} flex items-center transition-all duration-200 cursor-pointer ${
          expanded ? 'justify-between px-4' : 'justify-center'
        }`}
      >
        <div className="flex items-center gap-2">
          <span
            className={`w-2.5 h-2.5 rounded-full ${
              apiOnline
                ? 'bg-emerald-500 shadow-[0_0_0_4px_rgba(16,185,129,0.2)]'
                : 'bg-amber-500 shadow-[0_0_0_4px_rgba(245,158,11,0.2)]'
            }`}
          />
          {expanded && (
            <span className="text-[12.5px] font-semibold text-[#1d1a18]">
              {apiOnline ? 'API Online' : 'API Offline'}
            </span>
          )}
        </div>
        {expanded && (
          <span className="text-[11.5px] font-medium text-[#6e6760]">
            {docCount} {docCount === 1 ? 'PDF' : 'PDFs'}
          </span>
        )}
      </button>
    </aside>
    </div>
  )
}
