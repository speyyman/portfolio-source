/**
 * From frequency parameter to hertz. Leissa's parameter is Ω = ω a² √(ρh/D),
 * with a the side (square) or radius (circle), ρ the density, h the thickness
 * and D = E h³ / (12 (1 − ν²)) the flexural rigidity. So
 *
 *   f = Ω / (2π a²) · √(D / (ρh)).
 */
/** Typical handbook values for steel. */
export const STEEL = { E: 200e9, rho: 7850, nu: 0.3 };
/** The plates the demo describes: a 24 cm steel square and a 24 cm steel disc, both 1 mm thick. */
export const DEMO_SQUARE = { material: STEEL, a: 0.24, h: 0.001 };
export const DEMO_DISC = { material: STEEL, a: 0.12, h: 0.001 };
const rigidity = ({ material: m, h }) => (m.E * h ** 3) / (12 * (1 - m.nu ** 2));
/** Hertz for a frequency parameter Ω on a physical plate. */
export const hertz = (omega, p) => (omega / (2 * Math.PI * p.a * p.a)) * Math.sqrt(rigidity(p) / (p.material.rho * p.h));
/** Frequency parameter Ω for a frequency in hertz. */
export const omegaFor = (hz, p) => hz / hertz(1, p);
//# sourceMappingURL=plate.js.map