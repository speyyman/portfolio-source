/**
 * A plate driven at one point at one frequency. Each mode responds like a
 * damped oscillator, in proportion to how much it moves at the drive point:
 *
 *   w(x) = Σ_k φ_k(d) φ_k(x) / (Ω_k² − Ω² + 2iζ Ω_k Ω)
 *
 * with φ_k the mass-normalised mode shapes, d the drive point, Ω the drive
 * frequency parameter and ζ the damping ratio. Near a resonance one mode
 * dominates and its nodal lines are sharp; between resonances several modes
 * mix and the still lines blur or vanish. This is standard modal
 * superposition for a lightly damped linear system; the damping value is an
 * assumption, not a measurement.
 */
import { type Field, type Mode } from './field.js';
export type Plate = {
    modes: Mode[];
    /** Each mode sampled on the same grid. */
    fields: Field[];
};
/** Sample every mode once, so driving the plate is only sums. */
export declare function preparePlate(modes: Mode[], size: number): Plate;
export type DriveOptions = {
    /** Drive point in plate coordinates. */
    at: {
        x: number;
        y: number;
    };
    /** Damping ratio ζ. Default 0.004. */
    damping?: number;
    /**
     * Leave out modes whose gain at this frequency is below this fraction of the
     * largest. 0 (the default) keeps every mode; the demo uses 0.01, which keeps
     * the picture and makes a frame several times cheaper.
     */
    prune?: number;
};
export type Response = {
    /** Displacement amplitude |w| on the grid. */
    amplitude: Field;
    /**
     * Acceleration amplitude Ω²|w|: what sand feels. At exact resonance it is
     * φ_k(d) φ_k(x) / 2ζ whatever the mode, so high modes throw sand as hard as
     * low ones even though they move less.
     */
    acceleration: Field;
    /** In-phase and quadrature parts of w. */
    re: Float32Array;
    im: Float32Array;
    /** The mode contributing most at this frequency. */
    dominant: number;
};
export declare function drive(plate: Plate, omega: number, { at, damping, prune }: DriveOptions): Response;
/** The largest acceleration on the plate when mode k is driven at exact resonance. */
export declare function resonantPeak(plate: Plate, k: number, opts: DriveOptions): number;
/**
 * A fixed acceleration scale for sand: the median of the resonant peaks of all
 * modes. Against it, a plate driven at a resonance throws sand hard and a
 * plate driven between resonances barely at all, as with a real plate and a
 * drive of fixed strength.
 */
export declare function referenceAcceleration(plate: Plate, opts: DriveOptions): number;
/** Where on the grid each sample lies, for callers that draw fields. */
export declare const gridCoord: (i: number, size: number) => number;
//# sourceMappingURL=drive.d.ts.map