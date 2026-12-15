/**
 * Bessel functions of integer order for real arguments x ≥ 0.
 *
 * Where J_n is small (small x, or order above the argument) it comes from its
 * power series, which keeps full relative accuracy there:
 *
 *   J_n(x) = Σ (−1)^k (x/2)^{2k+n} / (k! (k+n)!)
 *
 * Elsewhere it comes from Bessel's integral, whose integrand is smooth and
 * periodic, so the trapezoid rule converges exponentially:
 *
 *   J_n(x) = (1/π) ∫₀^π cos(nτ − x sin τ) dτ
 *
 * I_n always comes from its series, whose terms are all positive:
 *
 *   I_n(x) = Σ (x/2)^{2k+n} / (k! (k+n)!)
 *
 * Accurate to about 1e-12 relative for 0 ≤ x ≤ 40 and n ≤ 30, which covers
 * every plate mode this library draws (tested against mpmath).
 */
/** Bessel function of the first kind, J_n(x), x ≥ 0. */
export declare function besselJ(n: number, x: number): number;
/** Modified Bessel function of the first kind, I_n(x), x ≥ 0. */
export declare const besselI: (n: number, x: number) => number;
/** dJ_n/dx, from J_n' = (J_{n−1} − J_{n+1}) / 2 (with J_{−1} = −J_1). */
export declare const besselJPrime: (n: number, x: number) => number;
/** dI_n/dx, from I_n' = (I_{n−1} + I_{n+1}) / 2 (with I_{−1} = I_1). */
export declare const besselIPrime: (n: number, x: number) => number;
//# sourceMappingURL=bessel.d.ts.map