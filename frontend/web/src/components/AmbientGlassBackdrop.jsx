import { useEffect, useRef } from 'react'

/**
 * Small, minimal floating frosted-glass particles positioned in viewport percentages.
 * Each particle gently floats in place, responds to subtle pointer parallax,
 * and blasts radially off-screen when the CrystalOrb is clicked before gliding back home.
 */
const PARTICLES = [
  // Top-left cluster
  { id: 'tl-ring', type: 'ring', xPct: 11, yPct: 14, size: 26, rot: 0, depth: 0.7, ampX: 7, ampY: 11, speed: 0.55, phase: 0.2 },
  { id: 'tl-bead', type: 'bead', xPct: 18, yPct: 24, size: 12, rot: 0, depth: 1.0, ampX: 9, ampY: 8, speed: 0.75, phase: 1.4 },
  { id: 'tl-mote', type: 'mote', xPct: 24, yPct: 16, size: 6, rot: 0, depth: 1.2, ampX: 6, ampY: 12, speed: 0.9, phase: 2.8 },

  // Top-right cluster
  { id: 'tr-pill', type: 'pill', xPct: 86, yPct: 13, w: 34, h: 14, rot: -14, depth: 0.8, ampX: 8, ampY: 10, speed: 0.6, phase: 0.9 },
  { id: 'tr-tile', type: 'tile', xPct: 78, yPct: 22, size: 22, rot: 16, depth: 0.9, ampX: 7, ampY: 12, speed: 0.68, phase: 2.1 },
  { id: 'tr-mote', type: 'mote', xPct: 91, yPct: 27, size: 7, rot: 0, depth: 1.15, ampX: 9, ampY: 9, speed: 0.85, phase: 3.7 },

  // Mid-left cluster
  { id: 'ml-tile', type: 'tile', xPct: 9, yPct: 46, size: 20, rot: -18, depth: 0.85, ampX: 8, ampY: 11, speed: 0.58, phase: 1.7 },
  { id: 'ml-bead', type: 'bead', xPct: 16, yPct: 56, size: 15, rot: 0, depth: 1.1, ampX: 10, ampY: 8, speed: 0.72, phase: 4.1 },

  // Mid-right cluster
  { id: 'mr-ring', type: 'ring', xPct: 89, yPct: 48, size: 22, rot: 0, depth: 0.75, ampX: 8, ampY: 10, speed: 0.62, phase: 2.5 },
  { id: 'mr-bead', type: 'bead', xPct: 82, yPct: 58, size: 14, rot: 0, depth: 1.05, ampX: 9, ampY: 11, speed: 0.8, phase: 0.6 },

  // Bottom-left cluster
  { id: 'bl-pill', type: 'pill', xPct: 12, yPct: 82, w: 32, h: 13, rot: 12, depth: 0.8, ampX: 9, ampY: 9, speed: 0.64, phase: 3.2 },
  { id: 'bl-bead', type: 'bead', xPct: 22, yPct: 76, size: 11, rot: 0, depth: 1.1, ampX: 7, ampY: 10, speed: 0.78, phase: 5.0 },
  { id: 'bl-mote', type: 'mote', xPct: 8, yPct: 68, size: 6, rot: 0, depth: 1.25, ampX: 6, ampY: 11, speed: 0.92, phase: 1.1 },

  // Bottom-right cluster
  { id: 'br-tile', type: 'tile', xPct: 85, yPct: 80, size: 24, rot: -12, depth: 0.85, ampX: 8, ampY: 10, speed: 0.56, phase: 4.6 },
  { id: 'br-bead', type: 'bead', xPct: 75, yPct: 84, size: 13, rot: 0, depth: 1.0, ampX: 10, ampY: 8, speed: 0.74, phase: 2.9 },
  { id: 'br-mote', type: 'mote', xPct: 92, yPct: 70, size: 7, rot: 0, depth: 1.2, ampX: 7, ampY: 12, speed: 0.88, phase: 0.4 },
]

export default function AmbientGlassBackdrop({ dimmed = false }) {
  const particleRefs = useRef([])
  const rippleRef = useRef(null)

  useEffect(() => {
    const prefersReduced =
      typeof window !== 'undefined' &&
      window.matchMedia &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches

    if (prefersReduced) return

    // Per-particle dynamic physics state (offset from home, velocity, spin, blast coast timer)
    const states = PARTICLES.map(() => ({
      ox: 0,
      oy: 0,
      vx: 0,
      vy: 0,
      rotOff: 0,
      vRot: 0,
      coastTimer: 0, // seconds before return spring ramps back up
    }))

    let pointerX = 0
    let pointerY = 0
    let smoothPX = 0
    let smoothPY = 0

    // Subtle full-screen shockwave ripple state
    let ripple = null

    const onPointerMove = (e) => {
      pointerX = (e.clientX / window.innerWidth - 0.5) * 2
      pointerY = (e.clientY / window.innerHeight - 0.5) * 2
    }

    const onOrbBlast = (e) => {
      const vw = window.innerWidth
      const vh = window.innerHeight
      const bx = e.detail?.x ?? vw / 2
      const by = e.detail?.y ?? vh * 0.42
      const intensity = Math.max(0.75, Math.min(1.5, e.detail?.intensity ?? 1))

      // Trigger subtle expanding frosted shockwave ripple from orb center
      ripple = {
        x: bx,
        y: by,
        r: 70,
        maxR: Math.hypot(vw, vh) * 0.95,
        alpha: 0.34 * intensity,
      }

      // Blast every tiny glass particle radially outward past the screen edges
      PARTICLES.forEach((p, idx) => {
        const st = states[idx]
        const homeX = (p.xPct / 100) * vw
        const homeY = (p.yPct / 100) * vh
        const curX = homeX + st.ox
        const curY = homeY + st.oy

        let dx = curX - bx
        let dy = curY - by
        const dist = Math.hypot(dx, dy) || 1
        dx /= dist
        dy /= dist

        // Add a slight organic angular jitter so trajectories feel natural
        const jitter = (Math.random() - 0.5) * 0.22
        const angle = Math.atan2(dy, dx) + jitter

        // Strong enough radial velocity to carry every particle completely off-screen
        const baseSpeed = (1850 + Math.random() * 850) * intensity * (0.85 + p.depth * 0.25)
        st.vx = Math.cos(angle) * baseSpeed
        st.vy = Math.sin(angle) * baseSpeed
        st.vRot = (Math.random() - 0.5) * 520 * intensity
        st.coastTimer = 0.42 + Math.random() * 0.14
      })
    }

    window.addEventListener('pointermove', onPointerMove, { passive: true })
    window.addEventListener('ember-orb-blast', onOrbBlast)

    let rafId = 0
    let last = performance.now()

    const tick = (now) => {
      const dt = Math.min(0.035, (now - last) / 1000)
      last = now
      const t = now * 0.001

      smoothPX += (pointerX - smoothPX) * 0.05
      smoothPY += (pointerY - smoothPY) * 0.05

      // Update expanding background shockwave ripple
      if (ripple && rippleRef.current) {
        ripple.r += (ripple.maxR - ripple.r) * 0.085 + 14
        ripple.alpha *= 0.92
        if (ripple.alpha < 0.008) {
          ripple = null
          rippleRef.current.style.opacity = '0'
        } else {
          const size = ripple.r * 2
          rippleRef.current.style.width = `${size}px`
          rippleRef.current.style.height = `${size}px`
          rippleRef.current.style.transform = `translate3d(${(ripple.x - ripple.r).toFixed(1)}px, ${(ripple.y - ripple.r).toFixed(1)}px, 0)`
          rippleRef.current.style.opacity = ripple.alpha.toFixed(3)
        }
      }

      // Update each minimal floating glass particle
      for (let i = 0; i < PARTICLES.length; i++) {
        const el = particleRefs.current[i]
        if (!el) continue
        const p = PARTICLES[i]
        const st = states[i]

        if (st.coastTimer > 0) {
          // Outward blast phase: gentle air drag so particles fly cleanly off-screen
          st.coastTimer = Math.max(0, st.coastTimer - dt)
          const drag = Math.exp(-dt * 1.45)
          st.vx *= drag
          st.vy *= drag
          st.vRot *= Math.exp(-dt * 2.0)
        } else {
          // Smooth damped spring pulls every particle back from off-screen to its exact home
          const stiffness = 6.8
          const damping = 4.6
          const ax = -st.ox * stiffness - st.vx * damping
          const ay = -st.oy * stiffness - st.vy * damping
          st.vx += ax * dt
          st.vy += ay * dt

          const aRot = -st.rotOff * 7.5 - st.vRot * 4.8
          st.vRot += aRot * dt
        }

        st.ox += st.vx * dt
        st.oy += st.vy * dt
        st.rotOff += st.vRot * dt

        // Calm idle floating orbit + whisper-soft pointer parallax
        const idleX = Math.sin(t * p.speed + p.phase) * p.ampX
        const idleY = Math.cos(t * p.speed * 0.85 + p.phase) * p.ampY
        const parX = -smoothPX * 11 * p.depth
        const parY = -smoothPY * 10 * p.depth

        const tx = idleX + parX + st.ox
        const ty = idleY + parY + st.oy
        const rot = p.rot + Math.sin(t * p.speed * 0.7 + p.phase) * 3.5 + st.rotOff

        // Subtle fade when far off-screen during blast, full visibility as it glides back home
        const disp = Math.hypot(st.ox, st.oy)
        const blastFade = disp > 260 ? Math.max(0, 1 - (disp - 260) / 520) : 1

        el.style.transform = `translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0) rotate(${rot.toFixed(2)}deg)`
        el.style.opacity = blastFade.toFixed(3)
      }

      rafId = requestAnimationFrame(tick)
    }

    rafId = requestAnimationFrame(tick)

    return () => {
      cancelAnimationFrame(rafId)
      window.removeEventListener('pointermove', onPointerMove)
      window.removeEventListener('ember-orb-blast', onOrbBlast)
    }
  }, [])

  return (
    <div
      aria-hidden="true"
      className={`fixed inset-0 pointer-events-none overflow-hidden z-0 transition-opacity duration-700 ${
        dimmed ? 'opacity-55' : 'opacity-100'
      }`}
    >
      {/* Soft ambient warm ember & champagne background clouds */}
      <div
        className="glass-drift-a absolute -top-24 -left-16 w-[480px] h-[480px] rounded-full blur-[95px]"
        style={{
          background:
            'radial-gradient(circle at 40% 40%, rgba(255, 118, 70, 0.18), rgba(255, 176, 132, 0.08) 54%, transparent 75%)',
        }}
      />
      <div
        className="glass-drift-b absolute top-[14%] -right-24 w-[520px] h-[520px] rounded-full blur-[105px]"
        style={{
          background:
            'radial-gradient(circle at 55% 45%, rgba(255, 178, 128, 0.22), rgba(255, 130, 86, 0.08) 52%, transparent 75%)',
        }}
      />
      <div
        className="glass-drift-c absolute -bottom-32 left-[30%] w-[560px] h-[400px] rounded-full blur-[110px]"
        style={{
          background:
            'radial-gradient(circle at 50% 50%, rgba(255, 102, 54, 0.13), rgba(255, 198, 160, 0.1) 56%, transparent 76%)',
        }}
      />

      {/* Full-viewport subtle frosted shockwave ripple triggered by CrystalOrb blast */}
      <div
        ref={rippleRef}
        className="fixed top-0 left-0 rounded-full border border-[#ff784e]/40 opacity-0 will-change-transform"
        style={{
          boxShadow: 'inset 0 0 28px rgba(255, 120, 78, 0.14), 0 0 24px rgba(255, 255, 255, 0.45)',
        }}
      />

      {/* Minimal tiny frosted-glass floating matter */}
      {PARTICLES.map((p, idx) => {
        const basePos = {
          left: `${p.xPct}%`,
          top: `${p.yPct}%`,
        }

        if (p.type === 'ring') {
          return (
            <div
              key={p.id}
              ref={(el) => {
                particleRefs.current[idx] = el
              }}
              style={{ ...basePos, width: p.size, height: p.size }}
              className="absolute -translate-x-1/2 -translate-y-1/2 rounded-full
                border-[3px] border-white/65 backdrop-blur-sm will-change-transform
                shadow-[0_6px_16px_rgba(29,26,24,0.05),inset_0_1px_2px_rgba(255,255,255,0.9)]"
            />
          )
        }

        if (p.type === 'pill') {
          return (
            <div
              key={p.id}
              ref={(el) => {
                particleRefs.current[idx] = el
              }}
              style={{ ...basePos, width: p.w, height: p.h }}
              className="absolute -translate-x-1/2 -translate-y-1/2 rounded-full
                bg-gradient-to-r from-white/65 via-white/30 to-white/15
                backdrop-blur-md border border-white/80 will-change-transform
                shadow-[0_6px_16px_rgba(29,26,24,0.05),inset_0_1px_1px_rgba(255,255,255,0.95)]"
            />
          )
        }

        if (p.type === 'tile') {
          return (
            <div
              key={p.id}
              ref={(el) => {
                particleRefs.current[idx] = el
              }}
              style={{ ...basePos, width: p.size, height: p.size }}
              className="absolute -translate-x-1/2 -translate-y-1/2 rounded-[7px]
                bg-gradient-to-br from-white/62 via-white/28 to-white/10
                backdrop-blur-md border border-white/80 will-change-transform
                shadow-[0_6px_16px_rgba(29,26,24,0.05),inset_0_1px_1px_rgba(255,255,255,0.95)]"
            />
          )
        }

        if (p.type === 'bead') {
          return (
            <div
              key={p.id}
              ref={(el) => {
                particleRefs.current[idx] = el
              }}
              style={{
                ...basePos,
                width: p.size,
                height: p.size,
                background:
                  'radial-gradient(circle at 32% 28%, rgba(255,255,255,0.92) 0%, rgba(255,255,255,0.28) 55%, rgba(255,120,78,0.16) 100%)',
              }}
              className="absolute -translate-x-1/2 -translate-y-1/2 rounded-full
                backdrop-blur-md border border-white/85 will-change-transform
                shadow-[0_5px_14px_rgba(29,26,24,0.06),inset_0_1px_2px_rgba(255,255,255,0.95)]"
            />
          )
        }

        // 'mote' — tiny luminous ember/ivory speck
        return (
          <div
            key={p.id}
            ref={(el) => {
              particleRefs.current[idx] = el
            }}
            style={{ ...basePos, width: p.size, height: p.size }}
            className="absolute -translate-x-1/2 -translate-y-1/2 rounded-full
              bg-[#ff784e]/45 border border-white/75 will-change-transform
              shadow-[0_0_10px_rgba(255,120,78,0.38)]"
          />
        )
      })}
    </div>
  )
}
