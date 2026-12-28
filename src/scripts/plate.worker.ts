// Works out how the steel plate moves at each pitch, away from the page so nothing stutters.
import { DEMO_SQUARE, drive, hertz, preparePlate, squareModes } from '../vendor/chladni/index.js'

const SIZE = 256

self.onmessage = ({ data: pitches }: MessageEvent<number[]>) => {
  const modes = squareModes({ terms: 20 })
  const plates = pitches.map((hz) => {
    const mode = modes.reduce((a, b) => (Math.abs(hertz(b.omega, DEMO_SQUARE) - hz) < Math.abs(hertz(a.omega, DEMO_SQUARE) - hz) ? b : a))
    // Driven at a corner, where every one of these patterns moves.
    const { values } = drive(preparePlate([mode], SIZE), mode.omega, { at: { x: 0.97, y: 0.97 } }).acceleration
    const peak = values.reduce((a, b) => Math.max(a, b), 0)
    return values.map((v) => v / peak)
  })
  self.postMessage({ size: SIZE, plates }, { transfer: plates.map((p) => p.buffer) })
}
