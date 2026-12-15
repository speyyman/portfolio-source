export type CircleMode = {
    plate: 'circle';
    /** Nodal diameters. */
    n: number;
    /** Nodal circles. */
    s: number;
    /** λ, the root of the frequency equation. */
    lambda: number;
    /** Frequency parameter Ω = ω a² √(ρh/D) = λ², a the radius. */
    omega: number;
    /** w = J_n(λr) + C I_n(λr). */
    C: number;
    /** Scale that makes ∫∫ w² dA = 1 over the unit disc. */
    norm: number;
};
/** J_n(λr) + C I_n(λr). */
export declare const circleRadial: (mode: CircleMode, r: number) => number;
export type CircleOptions = {
    /** Poisson's ratio. Default 0.3. */
    nu?: number;
    /** Largest number of nodal diameters. Default 8. */
    maxN?: number;
    /** Largest λ searched. Default 16 (Ω up to 256). */
    maxLambda?: number;
};
/** Modes of the free circular plate, rigid-body motions left out, sorted by frequency. */
export declare function circleModes({ nu, maxN, maxLambda }?: CircleOptions): CircleMode[];
/** Deflection of a circular-plate mode at (x, y) on the unit disc; 0 outside it. */
export declare function circleModeAt(mode: CircleMode, x: number, y: number): number;
/**
 * Radii of the nodal circles of a mode, inner first. Near the centre a mode
 * with n nodal diameters grows like rⁿ, so values below a millionth of the
 * largest are treated as zero rather than as sign changes.
 */
export declare function nodalCircles(mode: CircleMode): number[];
//# sourceMappingURL=circle.d.ts.map