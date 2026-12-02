import { useEffect, useRef } from 'react'
import { createPortal } from 'react-dom'

export default function CrystalOrb() {
  const canvasRef = useRef(null)
  const fxCanvasRef = useRef(null)

  useEffect(() => {
    const canvas = canvasRef.current
    const fxCanvas = fxCanvasRef.current
    if (!canvas || !fxCanvas) return
    const ctx = canvas.getContext('2d')
    const fxCtx = fxCanvas.getContext('2d')

    let W = 0
    let H = 0
    let fxW = 0
    let fxH = 0
    const dpr = Math.min(window.devicePixelRatio || 1, 2)

    function resize() {
      const rect = canvas.getBoundingClientRect()
      const nextW = Math.round(rect.width)
      const nextH = Math.round(rect.height)
      if (nextW && nextH && (nextW !== W || nextH !== H)) {
        W = nextW
        H = nextH
        canvas.width = Math.round(W * dpr)
        canvas.height = Math.round(H * dpr)
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
      }

      const nextFxW = window.innerWidth
      const nextFxH = window.innerHeight
      if (nextFxW && nextFxH && (nextFxW !== fxW || nextFxH !== fxH)) {
        fxW = nextFxW
        fxH = nextFxH
        fxCanvas.width = Math.round(fxW * dpr)
        fxCanvas.height = Math.round(fxH * dpr)
        fxCtx.setTransform(dpr, 0, 0, dpr, 0, 0)
      }
    }

    resize()
    const ro = new ResizeObserver(resize)
    ro.observe(canvas)
    window.addEventListener('resize', resize)

    let isHolding = false
    let holdTime = 0
    let pointerX = 0
    let pointerY = 0
    let hoverX = 0
    let hoverY = 0
    let isHover = false

    let sx = 1
    let sy = 1
    let vx = 0
    let vy = 0
    let ox = 0
    let oy = 0
    let vox = 0
    let voy = 0
    let glowEnergy = 0
    // Magnetic dark-matter cursor tracking state (local to sphere center)
    let matterX = 0
    let matterY = 0
    let matterPull = 0
    const shockwaves = []
    const sparks = []
    const BASE_R = 84

    const getCenter = () => ({ cx: W / 2, cy: 112 })

    function throwLight(intensity = 1) {
      const { cx, cy } = getCenter()
      const rect = canvas.getBoundingClientRect()
      const vx = rect.left + cx + ox
      const vy = rect.top + cy + oy
      glowEnergy = Math.min(1.4, glowEnergy + 0.9 * intensity)

      // Broadcast blast coordinates to the ambient background glass particles
      window.dispatchEvent(
        new CustomEvent('ember-orb-blast', {
          detail: {
            x: vx,
            y: vy,
            intensity,
          },
        })
      )

      shockwaves.push({
        x: vx,
        y: vy,
        r: BASE_R * 0.9,
        maxR: BASE_R * (2.8 + 0.8 * intensity),
        alpha: 0.72 * intensity,
        width: 9,
      })
      shockwaves.push({
        x: vx,
        y: vy,
        r: BASE_R * 0.75,
        maxR: BASE_R * (2.2 + 0.6 * intensity),
        alpha: 0.48 * intensity,
        width: 3.5,
      })

      const count = Math.floor(24 * intensity)
      for (let i = 0; i < count; i++) {
        const a = (Math.PI * 2 * i) / count + (Math.random() - 0.5) * 0.35
        const sp = (2.5 + Math.random() * 4.2) * intensity
        sparks.push({
          x: vx + Math.cos(a) * (BASE_R * 0.85),
          y: vy + Math.sin(a) * (BASE_R * 0.85),
          vx: Math.cos(a) * sp,
          vy: Math.sin(a) * sp,
          r: 2.0 + Math.random() * 3.8,
          alpha: 0.95,
          hue: 10 + Math.random() * 28,
          decay: 0.019 + Math.random() * 0.015,
        })
      }
    }

    function getLocal(e) {
      const r = canvas.getBoundingClientRect()
      return { x: e.clientX - r.left, y: e.clientY - r.top }
    }

    const onDown = (e) => {
      const { x, y } = getLocal(e)
      const { cx, cy } = getCenter()
      if (Math.hypot(x - (cx + ox), y - (cy + oy)) <= BASE_R * 1.2) {
        canvas.setPointerCapture(e.pointerId)
        isHolding = true
        holdTime = 0
        pointerX = x
        pointerY = y
        throwLight(0.85)
      }
    }

    const onMove = (e) => {
      const { x, y } = getLocal(e)
      const { cx, cy } = getCenter()
      hoverX = x
      hoverY = y
      isHover = Math.hypot(x - (cx + ox), y - (cy + oy)) <= BASE_R * 1.12
      if (isHolding) {
        pointerX = x
        pointerY = y
      }
    }

    const onLeave = () => {
      isHover = false
    }

    const onRelease = () => {
      if (!isHolding) return
      const power = Math.min(1.5, 0.85 + holdTime * 0.9)
      isHolding = false
      vx += 0.16 * power
      vy -= 0.15 * power
      throwLight(power)
    }

    canvas.addEventListener('pointerdown', onDown)
    canvas.addEventListener('pointermove', onMove)
    canvas.addEventListener('pointerleave', onLeave)
    canvas.addEventListener('pointerup', onRelease)
    canvas.addEventListener('pointercancel', onRelease)

    function drawCrystalSphere(t, alphaMult = 1) {
      ctx.save()
      ctx.globalAlpha = alphaMult

      ctx.beginPath()
      ctx.arc(0, 0, BASE_R, 0, Math.PI * 2)
      const shellGrad = ctx.createRadialGradient(
        -BASE_R * 0.34,
        -BASE_R * 0.38,
        6,
        0,
        0,
        BASE_R * 1.05
      )
      shellGrad.addColorStop(0, '#FFE4D6')
      shellGrad.addColorStop(0.32, '#FF8B63')
      shellGrad.addColorStop(0.75, '#FF4A1C')
      shellGrad.addColorStop(1, '#BD2500')
      ctx.fillStyle = shellGrad
      ctx.fill()

      ctx.save()
      ctx.beginPath()
      ctx.arc(0, 0, BASE_R - 6, 0, Math.PI * 2)
      ctx.clip()

      const bodyGrad = ctx.createRadialGradient(
        matterX * 0.45,
        26 + matterY * 0.35,
        8,
        matterX * 0.25,
        8 + matterY * 0.2,
        BASE_R
      )
      bodyGrad.addColorStop(0, '#574548')
      bodyGrad.addColorStop(0.55, '#2E2326')
      bodyGrad.addColorStop(1, '#181214')
      ctx.fillStyle = bodyGrad
      ctx.fillRect(-BASE_R, -BASE_R, BASE_R * 2, BASE_R * 2)

      // Dark-matter surface horizon: follows cursor like magnetic ferrofluid on hover,
      // and smoothly returns to calm ambient wave when cursor leaves the sphere.
      const ambientWaveY = -2 + Math.sin(t * 1.65) * 6.5 - glowEnergy * 5
      const clampedCursorY = Math.max(-BASE_R * 0.62, Math.min(BASE_R * 0.58, matterY))
      const baseWaveY = ambientWaveY * (1 - matterPull * 0.55) + clampedCursorY * (matterPull * 0.65)
      const tiltSlope = (matterX / BASE_R) * 0.34 * matterPull
      const idleMotion = 1 - matterPull * 0.58

      ctx.beginPath()
      ctx.moveTo(-BASE_R * 1.2, -BASE_R * 1.2)
      ctx.lineTo(BASE_R * 1.2, -BASE_R * 1.2)
      for (let px = BASE_R * 1.2; px >= -BASE_R * 1.2; px -= 5) {
        // Magnetic Gaussian crest that pulls the dark matter up/toward the cursor's X & Y
        const distFromCursor = px - matterX
        const gaussian = Math.exp(-(distFromCursor * distFromCursor) / (2 * 34 * 34))
        const pullStrength = (24 + Math.max(0, -matterY) * 0.28) * matterPull
        const cursorCrest = -gaussian * pullStrength

        const py =
          baseWaveY +
          (px - matterX * 0.3) * tiltSlope +
          cursorCrest +
          Math.sin(px * 0.042 + t * 2.1) * (8 * idleMotion + glowEnergy * 4) +
          Math.cos(px * 0.075 - t * 1.5) * (4 * idleMotion)
        ctx.lineTo(px, py)
      }
      ctx.closePath()
      const emberGrad = ctx.createRadialGradient(
        Math.sin(t * 1.1) * 16 * idleMotion + matterX * 0.25 * matterPull,
        baseWaveY - 14,
        6,
        0,
        -BASE_R * 0.35,
        BASE_R * 1.15
      )
      emberGrad.addColorStop(0, glowEnergy > 0.35 ? '#FFF0C2' : '#FFBA7A')
      emberGrad.addColorStop(0.36, '#FF5C1E')
      emberGrad.addColorStop(0.78, '#E02800')
      emberGrad.addColorStop(1, '#941400')
      ctx.fillStyle = emberGrad
      ctx.fill()

      const caustic = ctx.createRadialGradient(
        10,
        BASE_R * 0.62,
        4,
        0,
        BASE_R * 0.68,
        BASE_R * 0.72
      )
      caustic.addColorStop(0, `rgba(255, 198, 156, ${0.46 + glowEnergy * 0.28})`)
      caustic.addColorStop(0.5, `rgba(255, 96, 44, ${0.22 + glowEnergy * 0.2})`)
      caustic.addColorStop(1, 'rgba(255, 96, 44, 0)')
      ctx.fillStyle = caustic
      ctx.beginPath()
      ctx.arc(0, BASE_R * 0.62, BASE_R * 0.72, 0, Math.PI * 2)
      ctx.fill()

      ctx.save()
      ctx.rotate(-0.62)
      ctx.beginPath()
      ctx.ellipse(-6, -BASE_R * 0.56, BASE_R * 0.44, BASE_R * 0.18, 0, 0, Math.PI * 2)
      const spec1 = ctx.createLinearGradient(0, -BASE_R * 0.74, 0, -BASE_R * 0.36)
      spec1.addColorStop(0, 'rgba(255, 255, 255, 0.88)')
      spec1.addColorStop(0.55, 'rgba(255, 255, 255, 0.26)')
      spec1.addColorStop(1, 'rgba(255, 255, 255, 0)')
      ctx.fillStyle = spec1
      ctx.fill()
      ctx.restore()

      ctx.save()
      ctx.rotate(0.72)
      ctx.beginPath()
      ctx.ellipse(BASE_R * 0.62, 6, BASE_R * 0.08, BASE_R * 0.34, 0, 0, Math.PI * 2)
      ctx.fillStyle = 'rgba(255, 255, 255, 0.42)'
      ctx.fill()
      ctx.restore()

      ctx.restore()

      ctx.beginPath()
      ctx.arc(0, 0, BASE_R - 1, 0, Math.PI * 2)
      ctx.strokeStyle = `rgba(255, 255, 255, ${0.62 + glowEnergy * 0.3})`
      ctx.lineWidth = 2
      ctx.stroke()

      ctx.restore()
    }

    let rafId = 0
    let last = performance.now()
    function animate(now) {
      resize()
      if (!W || !H) {
        rafId = requestAnimationFrame(animate)
        return
      }
      const dt = Math.min(0.035, (now - last) / 1000)
      last = now
      const t = now * 0.001
      const { cx, cy } = getCenter()

      let targetSX = 1
      let targetSY = 1
      let targetOX = 0
      let targetOY = 0
      if (isHolding) {
        holdTime += dt
        const sq = Math.min(0.22, 0.09 + holdTime * 0.2)
        const tremor = holdTime > 0.35 ? Math.sin(t * 40) * 0.012 : 0
        targetSX = 1 + sq + tremor
        targetSY = 1 - sq * 0.92 - tremor
        targetOX = Math.max(-32, Math.min(32, (pointerX - cx) * 0.36))
        targetOY = Math.max(-22, Math.min(22, (pointerY - cy) * 0.36))
        glowEnergy = Math.min(1.25, glowEnergy + dt * 1.2)
        if (Math.random() < 0.32) {
          const a = Math.random() * Math.PI * 2
          const rect = canvas.getBoundingClientRect()
          sparks.push({
            x: rect.left + cx + ox + Math.cos(a) * BASE_R * 0.9,
            y: rect.top + cy + oy + Math.sin(a) * BASE_R * 0.9,
            vx: Math.cos(a) * (1.2 + Math.random() * 1.8),
            vy: Math.sin(a) * (1.2 + Math.random() * 1.8) - 0.5,
            r: 1.8 + Math.random() * 2.5,
            alpha: 0.85,
            hue: 14 + Math.random() * 24,
            decay: 0.028,
          })
        }
      } else {
        if (isHover) {
          targetSX = 1.03
          targetSY = 1.03
          targetOX = (hoverX - cx) * 0.05
          targetOY = (hoverY - cy) * 0.05
        }
        glowEnergy = Math.max(0, glowEnergy - dt * 1.4)
      }

      vx += ((targetSX - sx) * 150 - vx * 12) * dt
      vy += ((targetSY - sy) * 150 - vy * 12) * dt
      sx += vx * dt
      sy += vy * dt

      vox += ((targetOX - ox) * 110 - vox * 11) * dt
      voy += ((targetOY - oy) * 110 - voy * 11) * dt
      ox += vox * dt
      oy += voy * dt

      // Smoothly track cursor inside the sphere for the dark-matter attraction
      const activeTracking = isHover || isHolding
      const trackPtrX = isHolding ? pointerX : hoverX
      const trackPtrY = isHolding ? pointerY : hoverY
      const floatYNow = Math.sin(t * 1.5) * 5
      const targetMatterX = activeTracking
        ? Math.max(-BASE_R * 0.85, Math.min(BASE_R * 0.85, trackPtrX - (cx + ox)))
        : 0
      const targetMatterY = activeTracking
        ? Math.max(-BASE_R * 0.85, Math.min(BASE_R * 0.85, trackPtrY - (cy + oy + floatYNow)))
        : 0
      const targetPull = activeTracking ? 1 : 0
      const followLerp = 1 - Math.exp(-dt * (activeTracking ? 11 : 4.5))
      matterX += (targetMatterX - matterX) * followLerp
      matterY += (targetMatterY - matterY) * followLerp
      matterPull += (targetPull - matterPull) * (1 - Math.exp(-dt * (activeTracking ? 9 : 4.2)))

      ctx.clearRect(0, 0, W, H)
      fxCtx.clearRect(0, 0, fxW, fxH)

      const floatY = floatYNow
      const x = cx + ox
      const y = cy + oy + floatY

      // Map orb center into full-viewport coordinates for unclipped glow, shockwaves & sparks
      const rect = canvas.getBoundingClientRect()
      const screenX = rect.left + x
      const screenY = rect.top + y

      // Ambient radiant glow (unclipped on full-viewport FX canvas)
      fxCtx.save()
      const auraR = BASE_R * (1.55 + glowEnergy * 0.72)
      const aura = fxCtx.createRadialGradient(screenX, screenY, BASE_R * 0.4, screenX, screenY, auraR)
      aura.addColorStop(0, `rgba(255, 118, 64, ${0.32 + glowEnergy * 0.35})`)
      aura.addColorStop(0.55, `rgba(255, 74, 28, ${0.11 + glowEnergy * 0.2})`)
      aura.addColorStop(1, 'rgba(255, 74, 28, 0)')
      fxCtx.fillStyle = aura
      fxCtx.beginPath()
      fxCtx.arc(screenX, screenY, auraR, 0, Math.PI * 2)
      fxCtx.fill()
      fxCtx.restore()

      // Shockwaves (unclipped on full-viewport FX canvas — never cut off under heading text!)
      for (let i = shockwaves.length - 1; i >= 0; i--) {
        const sw = shockwaves[i]
        sw.r += (sw.maxR - sw.r) * 0.11 + 2.2
        sw.alpha *= 0.91
        if (sw.alpha < 0.02) {
          shockwaves.splice(i, 1)
          continue
        }
        fxCtx.save()
        fxCtx.strokeStyle = `rgba(255, 102, 48, ${sw.alpha})`
        fxCtx.lineWidth = sw.width * sw.alpha
        fxCtx.beginPath()
        fxCtx.arc(sw.x, sw.y, sw.r, 0, Math.PI * 2)
        fxCtx.stroke()
        fxCtx.restore()
      }

      // Sparks (unclipped on full-viewport FX canvas)
      for (let i = sparks.length - 1; i >= 0; i--) {
        const p = sparks[i]
        p.x += p.vx
        p.y += p.vy
        p.vx *= 0.96
        p.vy *= 0.96
        p.alpha -= p.decay
        if (p.alpha <= 0) {
          sparks.splice(i, 1)
          continue
        }
        fxCtx.save()
        const g = fxCtx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r * 2.4)
        g.addColorStop(0, `hsla(${p.hue}, 100%, 72%, ${p.alpha})`)
        g.addColorStop(1, `hsla(${p.hue}, 100%, 55%, 0)`)
        fxCtx.fillStyle = g
        fxCtx.beginPath()
        fxCtx.arc(p.x, p.y, p.r * 2.4, 0, Math.PI * 2)
        fxCtx.fill()
        fxCtx.restore()
      }

      // Seamless mirror reflection erased to 0% alpha (zero rectangle seam)
      ctx.save()
      const reflectY = cy + BASE_R * 2 + 8 - floatY * 0.45
      ctx.translate(x, reflectY)
      ctx.scale(sx, -sy)
      drawCrystalSphere(t, 0.26)
      ctx.restore()

      ctx.save()
      ctx.globalCompositeOperation = 'destination-out'
      const eraseStart = cy + BASE_R + 2
      const eraseEnd = cy + BASE_R + 68
      const eraseGrad = ctx.createLinearGradient(0, eraseStart, 0, eraseEnd)
      eraseGrad.addColorStop(0, 'rgba(0, 0, 0, 0.14)')
      eraseGrad.addColorStop(0.65, 'rgba(0, 0, 0, 0.82)')
      eraseGrad.addColorStop(1, 'rgba(0, 0, 0, 1)')
      ctx.fillStyle = eraseGrad
      ctx.fillRect(0, eraseStart, W + 20, H - eraseStart + 40)
      ctx.restore()

      // Main 3D Crystal Ember Sphere
      ctx.save()
      ctx.translate(x, y)
      ctx.scale(sx, sy)
      drawCrystalSphere(t, 1)
      ctx.restore()

      rafId = requestAnimationFrame(animate)
    }

    rafId = requestAnimationFrame(animate)

    return () => {
      cancelAnimationFrame(rafId)
      ro.disconnect()
      window.removeEventListener('resize', resize)
      canvas.removeEventListener('pointerdown', onDown)
      canvas.removeEventListener('pointermove', onMove)
      canvas.removeEventListener('pointerleave', onLeave)
      canvas.removeEventListener('pointerup', onRelease)
      canvas.removeEventListener('pointercancel', onRelease)
    }
  }, [])

  return (
    <>
      {typeof document !== 'undefined' &&
        createPortal(
          <canvas
            ref={fxCanvasRef}
            aria-hidden="true"
            className="fixed inset-0 w-screen h-screen pointer-events-none z-[1]"
          />,
          document.body
        )}
      <canvas
        ref={canvasRef}
        className="w-full h-[275px] block cursor-grab active:cursor-grabbing select-none touch-none"
      />
    </>
  )
}
