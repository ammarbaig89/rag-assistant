import { useEffect, useRef } from 'react'

/**
 * AmbientGlassBackdrop
 *
 * Renders a layered, GPU-accelerated spatial glass backdrop:
 *  - Soft drifting warm ember / champagne light clouds
 *  - Translucent frosted-glass architectural prisms, spheres, and rings
 *  - Subtle luminous floating motes
 *  - Whisper-soft 60fps mouse parallax across depth planes
 *
 * Strictly pointer-events-none and z-0 so it never interferes with UI interactions.
 */
export default function AmbientGlassBackdrop({ dimmed = false }) {
  const layerFarRef = useRef(null)
  const layerMidRef = useRef(null)
  const layerNearRef = useRef(null)

  useEffect(() => {
    const prefersReduced =
      typeof window !== 'undefined' &&
      window.matchMedia &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches

    if (prefersReduced) return

    let targetX = 0
    let targetY = 0
    let currentX = 0
    let currentY = 0
    let rafId = null

    const onPointerMove = (e) => {
      const nx = (e.clientX / window.innerWidth - 0.5) * 2 // -1..1
      const ny = (e.clientY / window.innerHeight - 0.5) * 2
      targetX = nx
      targetY = ny
    }

    const tick = () => {
      currentX += (targetX - currentX) * 0.045
      currentY += (targetY - currentY) * 0.045

      if (layerFarRef.current) {
        layerFarRef.current.style.transform = `translate3d(${(-currentX * 8).toFixed(2)}px, ${(-currentY * 8).toFixed(2)}px, 0)`
      }
      if (layerMidRef.current) {
        layerMidRef.current.style.transform = `translate3d(${(-currentX * 15).toFixed(2)}px, ${(-currentY * 14).toFixed(2)}px, 0)`
      }
      if (layerNearRef.current) {
        layerNearRef.current.style.transform = `translate3d(${(-currentX * 22).toFixed(2)}px, ${(-currentY * 19).toFixed(2)}px, 0)`
      }

      rafId = requestAnimationFrame(tick)
    }

    window.addEventListener('pointermove', onPointerMove, { passive: true })
    rafId = requestAnimationFrame(tick)

    return () => {
      window.removeEventListener('pointermove', onPointerMove)
      if (rafId) cancelAnimationFrame(rafId)
    }
  }, [])

  return (
    <div
      aria-hidden="true"
      className={`fixed inset-0 pointer-events-none overflow-hidden z-0 transition-opacity duration-700 ${
        dimmed ? 'opacity-65' : 'opacity-100'
      }`}
    >
      {/* 1. Far Depth Plane — Slow-breathing warm ember & champagne light clouds */}
      <div
        ref={layerFarRef}
        className="absolute inset-0 will-change-transform"
      >
        <div
          className="glass-drift-a absolute -top-24 -left-16 w-[520px] h-[520px] rounded-full blur-[95px]"
          style={{
            background:
              'radial-gradient(circle at 40% 40%, rgba(255, 118, 70, 0.22), rgba(255, 176, 132, 0.1) 52%, transparent 74%)',
          }}
        />
        <div
          className="glass-drift-b absolute top-[12%] -right-24 w-[560px] h-[560px] rounded-full blur-[105px]"
          style={{
            background:
              'radial-gradient(circle at 55% 45%, rgba(255, 178, 128, 0.26), rgba(255, 130, 86, 0.1) 50%, transparent 75%)',
          }}
        />
        <div
          className="glass-drift-c absolute -bottom-32 left-[28%] w-[620px] h-[440px] rounded-full blur-[110px]"
          style={{
            background:
              'radial-gradient(circle at 50% 50%, rgba(255, 102, 54, 0.16), rgba(255, 198, 160, 0.12) 55%, transparent 76%)',
          }}
        />
      </div>

      {/* 2. Mid Depth Plane — Sculpted frosted-glass architectural prisms & rings */}
      <div
        ref={layerMidRef}
        className="absolute inset-0 will-change-transform"
      >
        {/* Top-Right Frosted Glass Prism Card */}
        <div
          className="glass-float-slow absolute top-[9%] right-[7%] w-[210px] h-[142px] rounded-[34px]
            bg-gradient-to-br from-white/55 via-white/25 to-white/10
            backdrop-blur-2xl border border-white/75
            shadow-[0_24px_60px_rgba(29,26,24,0.06),inset_0_1.5px_1px_rgba(255,255,255,0.92),inset_0_-10px_24px_rgba(255,120,78,0.08)]"
          style={{ '--rot': '-8deg' }}
        >
          <div
            className="absolute inset-[10px] rounded-[24px] border border-white/45"
            style={{
              background:
                'linear-gradient(135deg, rgba(255,255,255,0.42) 0%, rgba(255,255,255,0.02) 60%, rgba(255,120,78,0.07) 100%)',
            }}
          />
          <div className="absolute top-4 left-5 w-16 h-1.5 rounded-full bg-white/70" />
          <div className="absolute top-8 left-5 w-10 h-1.5 rounded-full bg-white/45" />
        </div>

        {/* Top-Left Hollow Crystal Ring */}
        <div
          className="glass-float-med absolute top-[14%] left-[12%] w-[148px] h-[148px] rounded-full
            border-[14px] border-white/45 backdrop-blur-md
            shadow-[0_20px_48px_rgba(29,26,24,0.05),inset_0_2px_6px_rgba(255,255,255,0.85),0_0_0_1px_rgba(255,255,255,0.65)]"
        >
          <div
            className="absolute inset-0 rounded-full"
            style={{
              background:
                'radial-gradient(circle at 28% 24%, rgba(255,255,255,0.55), transparent 55%)',
            }}
          />
        </div>

        {/* Bottom-Left Tilted Frosted Glass Tile */}
        <div
          className="glass-float-reverse absolute bottom-[11%] left-[9%] w-[168px] h-[168px] rounded-[36px]
            bg-gradient-to-tr from-white/48 via-white/22 to-white/8
            backdrop-blur-2xl border border-white/70
            shadow-[0_26px_64px_rgba(29,26,24,0.06),inset_0_1.5px_1px_rgba(255,255,255,0.9),inset_0_-12px_28px_rgba(255,134,86,0.07)]"
          style={{ '--rot': '14deg' }}
        >
          <div
            className="absolute inset-0 rounded-[36px]"
            style={{
              background:
                'linear-gradient(125deg, rgba(255,255,255,0.5) 0%, transparent 45%, rgba(255,112,67,0.06) 100%)',
            }}
          />
        </div>

        {/* Bottom-Right Elongated Frosted Glass Capsule */}
        <div
          className="glass-float-med absolute bottom-[13%] right-[9%] w-[228px] h-[84px] rounded-full
            bg-gradient-to-r from-white/52 via-white/24 to-white/12
            backdrop-blur-2xl border border-white/75
            shadow-[0_22px_52px_rgba(29,26,24,0.055),inset_0_1.5px_1px_rgba(255,255,255,0.92),inset_0_-8px_20px_rgba(255,112,67,0.09)]"
          style={{ '--rot': '-12deg' }}
        >
          <div
            className="absolute top-2.5 left-6 right-12 h-3 rounded-full"
            style={{
              background:
                'linear-gradient(90deg, rgba(255,255,255,0.72), rgba(255,255,255,0.08))',
            }}
          />
        </div>
      </div>

      {/* 3. Near Depth Plane — Translucent Glass Bubbles & Luminous Ember Motes */}
      <div
        ref={layerNearRef}
        className="absolute inset-0 will-change-transform"
      >
        {/* Mid-Right Frosted Glass Sphere */}
        <div
          className="glass-float-bob absolute top-[46%] right-[11%] w-[78px] h-[78px] rounded-full
            backdrop-blur-xl border border-white/80
            shadow-[0_18px_38px_rgba(29,26,24,0.07),inset_0_2px_6px_rgba(255,255,255,0.95),inset_0_-8px_16px_rgba(255,100,52,0.12)]"
          style={{
            background:
              'radial-gradient(circle at 30% 26%, rgba(255,255,255,0.85) 0%, rgba(255,255,255,0.28) 45%, rgba(255,160,120,0.12) 100%)',
          }}
        />

        {/* Mid-Left Small Glass Bead */}
        <div
          className="glass-float-slow absolute top-[49%] left-[15%] w-[46px] h-[46px] rounded-full
            backdrop-blur-xl border border-white/85
            shadow-[0_12px_28px_rgba(29,26,24,0.06),inset_0_2px_4px_rgba(255,255,255,0.95),inset_0_-6px_12px_rgba(255,120,78,0.14)]"
          style={{
            background:
              'radial-gradient(circle at 32% 28%, rgba(255,255,255,0.9) 0%, rgba(255,255,255,0.24) 55%, rgba(255,120,78,0.12) 100%)',
          }}
        />

        {/* Upper-Center-Right Tiny Glass Droplet */}
        <div
          className="glass-float-reverse absolute top-[24%] right-[25%] w-[28px] h-[28px] rounded-full
            backdrop-blur-md border border-white/80
            shadow-[0_8px_20px_rgba(29,26,24,0.05),inset_0_1px_3px_rgba(255,255,255,0.95)]"
          style={{
            background:
              'radial-gradient(circle at 32% 30%, rgba(255,255,255,0.92), rgba(255,255,255,0.22) 65%, rgba(255,120,78,0.14) 100%)',
          }}
        />

        {/* Soft luminous floating dust motes */}
        <span className="glass-mote absolute top-[22%] left-[26%] w-2 h-2 rounded-full bg-[#ff784e]/40 blur-[0.5px]" />
        <span
          className="glass-mote absolute top-[34%] right-[22%] w-2.5 h-2.5 rounded-full bg-white/85 shadow-[0_0_12px_rgba(255,120,78,0.45)]"
          style={{ animationDelay: '-3.5s' }}
        />
        <span
          className="glass-mote absolute bottom-[28%] left-[24%] w-2 h-2 rounded-full bg-white/80 shadow-[0_0_10px_rgba(255,74,28,0.35)]"
          style={{ animationDelay: '-6.2s' }}
        />
        <span
          className="glass-mote absolute bottom-[24%] right-[28%] w-1.5 h-1.5 rounded-full bg-[#ff4a1c]/35 blur-[0.5px]"
          style={{ animationDelay: '-2.1s' }}
        />
        <span
          className="glass-mote absolute top-[62%] left-[19%] w-1.5 h-1.5 rounded-full bg-white/90"
          style={{ animationDelay: '-8.4s' }}
        />
      </div>
    </div>
  )
}
