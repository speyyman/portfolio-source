/**
 * A plate on a bench: modes, a drive at one point and one frequency, and sand.
 * The demo, the essay figures and the film all drive the same object.
 */
import { circleModes } from './circle.js';
import { drive, preparePlate, referenceAcceleration } from './drive.js';
import { nodalLines } from './field.js';
import { DEMO_DISC, DEMO_SQUARE, hertz, omegaFor } from './plate.js';
import { Sand } from './sand.js';
import { squareModes } from './square.js';
const DEFAULT_AT = { x: 0.83, y: 0.31 };
const resolveAt = (shape, at) => shape === 'circle' && Math.hypot(at.x, at.y) > 0.95 ? { x: 0.7, y: 0.25 } : at;
/** Compute a bench's modes, fields and reference acceleration: the slow part, about 0.3 s on a laptop. */
export function prepareBench({ shape = 'square', physical, size = 128, maxHz = 1600, at = DEFAULT_AT, damping = 0.004, prune = 0.01, } = {}) {
    const phys = physical ?? (shape === 'square' ? DEMO_SQUARE : DEMO_DISC);
    const maxOmega = omegaFor(maxHz, phys);
    const modes = shape === 'square'
        ? squareModes({ terms: 16 }).filter((m) => m.omega <= maxOmega)
        : circleModes({ maxN: 14, maxLambda: Math.sqrt(maxOmega) + 0.3 }).filter((m) => m.omega <= maxOmega);
    const plate = preparePlate(modes, size);
    return { modes, fields: plate.fields, reference: referenceAcceleration(plate, { at: resolveAt(shape, at), damping, prune }) };
}
export const labelFor = (m) => m.plate === 'square' ? `${m.symmetry.x}${m.symmetry.y}${m.symmetry.diagonal === '-' ? '' : m.symmetry.diagonal}` : `${m.n},${m.s}`;
export class Bench {
    shape;
    physical;
    plate;
    sand;
    resonances;
    opts;
    reference;
    hz = 0;
    acceleration;
    /** The plate's displacement in the phase that carries most of the motion: its zero set is the nodal lines. */
    shapeField;
    dominant = 0;
    constructor({ shape = 'square', physical, size = 128, grains = 20000, seed = 1, maxHz = 1600, at = DEFAULT_AT, damping = 0.004, prune = 0.01, prepared, } = {}) {
        this.shape = shape;
        this.physical = physical ?? (shape === 'square' ? DEMO_SQUARE : DEMO_DISC);
        const p = prepared ?? prepareBench({ shape, physical, size, maxHz, at, damping, prune });
        this.plate = { modes: p.modes, fields: p.fields };
        this.resonances = p.modes.map((m, index) => ({ index, hz: hertz(m.omega, this.physical), omega: m.omega, label: labelFor(m) }));
        this.sand = new Sand({ count: grains, seed, plate: shape });
        this.opts = { at: resolveAt(shape, at), damping, prune };
        this.reference = p.reference;
        const n = p.fields[0]?.size ?? size;
        this.acceleration = { size: n, values: new Float32Array(n * n) };
        this.shapeField = { size: n, values: new Float32Array(n * n) };
        this.setHz(this.resonances[0]?.hz ?? 100);
    }
    get drivePoint() {
        return this.opts.at;
    }
    /** Move the drive point (plate coordinates). */
    setDrive(at) {
        this.opts = { ...this.opts, at };
        this.reference = referenceAcceleration(this.plate, this.opts);
        this.setHz(this.hz);
    }
    setHz(hz) {
        this.hz = hz;
        const r = drive(this.plate, omegaFor(hz, this.physical), this.opts);
        this.acceleration = r.acceleration;
        this.dominant = r.dominant;
        let re = 0;
        let im = 0;
        for (let i = 0; i < r.re.length; i++) {
            re += r.re[i] ** 2;
            im += r.im[i] ** 2;
        }
        this.shapeField = { size: r.amplitude.size, values: re > im ? r.re : r.im };
    }
    /** Peak acceleration now, relative to a typical resonance: under about 0.05 the sand stays put. */
    get strength() {
        let max = 0;
        for (const v of this.acceleration.values)
            max = Math.max(max, v);
        return max / this.reference;
    }
    /** Replace the sand with a fresh, evenly spread set of `count` grains. */
    setGrains(count, seed = 1) {
        this.sand = new Sand({ count, seed, plate: this.shape });
    }
    /** Move the sand `steps` times at the current frequency. Returns grains moved in the last step. */
    step(steps = 1) {
        let moved = 0;
        for (let i = 0; i < steps; i++)
            moved = this.sand.step(this.acceleration, { scale: this.reference });
        return moved;
    }
    /** The nodal lines of the current motion, as segments in plate coordinates. */
    nodalLines() {
        return nodalLines(this.shapeField, this.shape);
    }
    /** The resonance nearest to a frequency (by ratio). */
    nearest(hz) {
        let best;
        for (const r of this.resonances)
            if (!best || Math.abs(Math.log(r.hz / hz)) < Math.abs(Math.log(best.hz / hz)))
                best = r;
        return best;
    }
}
//# sourceMappingURL=bench.js.map