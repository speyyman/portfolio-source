/**
 * Sand on a vibrating plate. Where the plate moves hard, grains are thrown up
 * and land somewhere a little different; where it does not move, they stay.
 * So grains random-walk with a step that grows with the local amplitude, and
 * collect where the amplitude is zero: the nodal lines. Below a threshold the
 * plate cannot throw a grain at all, which is why a plate driven between
 * resonances leaves the last pattern in place.
 *
 * Grains the plate is too weak to throw are not quite still either: while the
 * plate is ringing they creep slowly down the slope of its motion, towards the
 * nodal lines. Faraday saw this on a gently vibrating plate, where small heaps
 * "often slowly travel towards the quiescent lines" (1831, §6). Without the
 * creep, grains would stop on the edge of the zone too weak to throw them,
 * not on the lines themselves.
 *
 * This is a deliberately simple model of the mechanism Chladni and Faraday
 * describe (heavy grains go to the nodal lines). It leaves out bouncing
 * dynamics, friction, air currents (which carry very light powder to the
 * antinodes instead, as Faraday showed in 1831) and grains falling off the
 * edge.
 */
import { type Field, type PlateShape } from './field.js';
/** Mulberry32: a small seeded generator, so a run of sand is repeatable. */
export declare function mulberry32(seed: number): () => number;
export type SandOptions = {
    /** Number of grains. Default 20,000. */
    count?: number;
    seed?: number;
    plate?: PlateShape;
};
export type StepOptions = {
    /** Acceleration below which a grain is not thrown, as a fraction of `scale` (the plate must out-accelerate gravity). Default 0.05. */
    threshold?: number;
    /** Acceleration that counts as a full-strength throw. */
    scale: number;
    /** Jump length, in plate units, for a grain at full strength. Default 0.04. */
    jump?: number;
    /** How far an unthrown grain creeps per step towards stiller plate, in plate units. Default 0.004. */
    creep?: number;
};
export declare class Sand {
    readonly x: Float32Array;
    readonly y: Float32Array;
    readonly plate: PlateShape;
    private readonly rand;
    constructor({ count, seed, plate }?: SandOptions);
    get count(): number;
    /** Spread the grains evenly at random over the plate. */
    scatter(): void;
    /** A standard normal deviate (Box–Muller). */
    private gauss;
    /**
     * Move every grain once, given the plate's acceleration field. A thrown grain
     * lands a random distance away that grows with the local acceleration, so
     * grains wander out of busy regions and stop where the plate is still.
     * Returns how many moved.
     */
    step(acceleration: Field, { threshold, scale, jump, creep }: StepOptions): number;
    /** Mean of a field under the grains, relative to `scale`: near zero once they sit on nodal lines. */
    meanUnder(field: Field, scale: number): number;
}
//# sourceMappingURL=sand.d.ts.map