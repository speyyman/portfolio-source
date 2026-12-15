/**
 * chladni: vibration modes of free square and circular plates (Kirchhoff
 * plate theory), their nodal lines, a plate driven at one frequency, and sand
 * that finds the still lines.
 *
 * @packageDocumentation
 */
export { besselJ, besselI, besselJPrime, besselIPrime } from './bessel.js';
export { symmetricEigen, matrix } from './linalg.js';
export { squareModes, squareModeAt, membraneModeAt, gaussLegendre, legendre, } from './square.js';
export { circleModes, circleModeAt, circleRadial, nodalCircles } from './circle.js';
export { modeField, nodalLines, sample, coord, isInside } from './field.js';
export { preparePlate, drive, resonantPeak, referenceAcceleration } from './drive.js';
export { Sand, mulberry32 } from './sand.js';
export { hertz, omegaFor, STEEL, DEMO_SQUARE, DEMO_DISC } from './plate.js';
export { Bench, labelFor, prepareBench } from './bench.js';
//# sourceMappingURL=index.js.map