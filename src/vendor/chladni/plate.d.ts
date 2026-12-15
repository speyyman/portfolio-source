/**
 * From frequency parameter to hertz. Leissa's parameter is Ω = ω a² √(ρh/D),
 * with a the side (square) or radius (circle), ρ the density, h the thickness
 * and D = E h³ / (12 (1 − ν²)) the flexural rigidity. So
 *
 *   f = Ω / (2π a²) · √(D / (ρh)).
 */
export type Material = {
    /** Young's modulus, Pa. */
    E: number;
    /** Density, kg/m³. */
    rho: number;
    /** Poisson's ratio. */
    nu: number;
};
/** Typical handbook values for steel. */
export declare const STEEL: Material;
export type PhysicalPlate = {
    material: Material;
    /** Side of the square or radius of the disc, metres. */
    a: number;
    /** Thickness, metres. */
    h: number;
};
/** The plates the demo describes: a 24 cm steel square and a 24 cm steel disc, both 1 mm thick. */
export declare const DEMO_SQUARE: PhysicalPlate;
export declare const DEMO_DISC: PhysicalPlate;
/** Hertz for a frequency parameter Ω on a physical plate. */
export declare const hertz: (omega: number, p: PhysicalPlate) => number;
/** Frequency parameter Ω for a frequency in hertz. */
export declare const omegaFor: (hz: number, p: PhysicalPlate) => number;
//# sourceMappingURL=plate.d.ts.map