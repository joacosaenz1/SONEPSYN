// Las láminas se diseñan en una grilla de 1440 × 810, igual que el PDF original.
// u(72) es una medida de 72 unidades que escala con el ancho de la lámina.
export const u = (n: number) => `calc(var(--u) * ${n})`;
