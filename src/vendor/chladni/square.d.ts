/** Gauss–Legendre nodes and weights on [−1, 1]. */
export declare function gaussLegendre(n: number): {
    x: Float64Array;
    w: Float64Array;
};
/**
 * Orthonormal Legendre polynomials q_0..q_{n−1} and their first two
 * derivatives at x: q_i = √((2i+1)/2) P_i.
 */
export declare function legendre(n: number, x: number): {
    q: Float64Array;
    d1: Float64Array;
    d2: Float64Array;
};
/** Symmetry of a square-plate mode about the centre lines x = 0, y = 0 and the diagonal y = x. */
export type SquareSymmetry = {
    /** 'S' symmetric or 'A' antisymmetric about x = 0 (the parity of the polynomials in x). */
    x: 'S' | 'A';
    y: 'S' | 'A';
    /** About the diagonal y = x, for modes that are not part of a degenerate pair; '-' otherwise. */
    diagonal: 'S' | 'A' | '-';
};
export type SquareMode = {
    plate: 'square';
    /** Frequency parameter Ω = ω a² √(ρh/D), a the side length. */
    omega: number;
    symmetry: SquareSymmetry;
    /** Ritz coefficients c[i * terms + j] of q_i(x) q_j(y). */
    coefficients: Float64Array;
    terms: number;
};
export type SquareOptions = {
    /** Poisson's ratio. Default 0.3. */
    nu?: number;
    /** Polynomials per direction. Default 16 (256 trial functions). */
    terms?: number;
};
/**
 * The modes of the free square plate, rigid-body motions left out, sorted by
 * frequency. With 16 terms per direction the 38 modes below Ω ≈ 379 (1,600 Hz
 * on the demo plate) differ from a 22-term solution by less than 1 part in
 * 50,000 (test/square.test.ts).
 */
export declare function squareModes({ nu, terms }?: SquareOptions): SquareMode[];
/** Deflection of a square-plate mode at (x, y), −1 ≤ x, y ≤ 1. */
export declare function squareModeAt(mode: SquareMode, x: number, y: number): number;
/**
 * The classical approximation (Leissa 1969, eq. 4.70, after Waller):
 * free-membrane modes cos(mπx′) cos(nπy′) ± cos(nπx′) cos(mπy′), with x′, y′ in
 * [0, 1]. Quick and pretty, but not a solution of the plate equation: its
 * nodal lines are close to a real plate's only for some (m, n).
 */
export declare function membraneModeAt(m: number, n: number, sign: 1 | -1, x: number, y: number): number;
//# sourceMappingURL=square.d.ts.map