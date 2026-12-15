/**
 * Eigenvalues and eigenvectors of a real symmetric matrix by the cyclic Jacobi
 * method: slow for big matrices, but simple, robust and accurate, and the
 * plate problems here split into blocks of at most a few dozen rows.
 */
/** A dense square matrix, row-major. */
export type Matrix = {
    n: number;
    a: Float64Array;
};
export declare const matrix: (n: number) => Matrix;
export type Eigen = {
    /** Eigenvalues in ascending order. */
    values: number[];
    /** vectors[k] is the unit eigenvector for values[k]. */
    vectors: Float64Array[];
};
export declare function symmetricEigen(m: Matrix, { tolerance, maxSweeps }?: {
    tolerance?: number | undefined;
    maxSweeps?: number | undefined;
}): Eigen;
//# sourceMappingURL=linalg.d.ts.map