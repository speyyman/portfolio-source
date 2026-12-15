/**
 * Mode shapes sampled on a grid, and the nodal lines in them.
 *
 * A field covers −1 ≤ x, y ≤ 1 with `size × size` samples at cell centres,
 * row-major, y downwards in the array (row 0 is y = −1). For the circular
 * plate, samples outside the unit disc are 0 and `inside` says which are real.
 */
import { type CircleMode } from './circle.js';
import { type SquareMode } from './square.js';
export type Mode = SquareMode | CircleMode;
export type PlateShape = Mode['plate'];
export type Field = {
    size: number;
    values: Float32Array;
};
/** Plate coordinate of grid index i (cell centre). */
export declare const coord: (i: number, size: number) => number;
export declare const isInside: (plate: PlateShape, x: number, y: number) => boolean;
/** Sample a mode on a grid. Square modes are mass-normalised on the square, circle modes on the disc. */
export declare function modeField(mode: Mode, size: number): Field;
/** Bilinear sample of a field at plate coordinates (x, y). */
export declare function sample(field: Field, x: number, y: number): number;
/**
 * Nodal lines by marching squares on the zero level: segments as flat
 * [x1, y1, x2, y2, ...] in plate coordinates. On the circular plate, cells that
 * reach outside the disc are skipped.
 */
export declare function nodalLines(field: Field, plate?: PlateShape): Float32Array;
//# sourceMappingURL=field.d.ts.map