import { type Plate } from './drive.js';
import { type Field, type Mode, type PlateShape } from './field.js';
import { type PhysicalPlate } from './plate.js';
import { Sand } from './sand.js';
export type Resonance = {
    index: number;
    hz: number;
    omega: number;
    /** Square: symmetry about x, y and the diagonal (S/A); circle: n nodal diameters, s nodal circles. */
    label: string;
};
export type BenchOptions = {
    shape?: PlateShape;
    /** Physical plate for the hertz figures. Defaults: 24 cm square or 24 cm disc of 1 mm steel. */
    physical?: PhysicalPlate;
    /** Grid size for fields. Default 128. */
    size?: number;
    grains?: number;
    seed?: number;
    /** Highest frequency of interest; modes above it are left out. Default 1600 Hz. */
    maxHz?: number;
    /** Drive point in plate coordinates. Default near the edge, where a bow would touch. */
    at?: {
        x: number;
        y: number;
    };
    damping?: number;
    /** See DriveOptions.prune. Default 0.01. */
    prune?: number;
    /**
     * The expensive part (modes, sampled fields, reference acceleration), computed
     * elsewhere, for example in a Web Worker by `prepareBench` with the same options.
     */
    prepared?: PreparedBench;
};
/** Everything a Bench computes up front, in a form that can cross a worker boundary. */
export type PreparedBench = {
    modes: Mode[];
    fields: Field[];
    reference: number;
};
/** Compute a bench's modes, fields and reference acceleration: the slow part, about 0.3 s on a laptop. */
export declare function prepareBench({ shape, physical, size, maxHz, at, damping, prune, }?: Omit<BenchOptions, 'prepared' | 'grains' | 'seed'>): PreparedBench;
export declare const labelFor: (m: Mode) => string;
export declare class Bench {
    readonly shape: PlateShape;
    readonly physical: PhysicalPlate;
    readonly plate: Plate;
    sand: Sand;
    readonly resonances: Resonance[];
    private opts;
    private reference;
    hz: number;
    acceleration: Field;
    /** The plate's displacement in the phase that carries most of the motion: its zero set is the nodal lines. */
    shapeField: Field;
    dominant: number;
    constructor({ shape, physical, size, grains, seed, maxHz, at, damping, prune, prepared, }?: BenchOptions);
    get drivePoint(): {
        x: number;
        y: number;
    };
    /** Move the drive point (plate coordinates). */
    setDrive(at: {
        x: number;
        y: number;
    }): void;
    setHz(hz: number): void;
    /** Peak acceleration now, relative to a typical resonance: under about 0.05 the sand stays put. */
    get strength(): number;
    /** Replace the sand with a fresh, evenly spread set of `count` grains. */
    setGrains(count: number, seed?: number): void;
    /** Move the sand `steps` times at the current frequency. Returns grains moved in the last step. */
    step(steps?: number): number;
    /** The nodal lines of the current motion, as segments in plate coordinates. */
    nodalLines(): Float32Array<ArrayBufferLike>;
    /** The resonance nearest to a frequency (by ratio). */
    nearest(hz: number): Resonance | undefined;
}
//# sourceMappingURL=bench.d.ts.map