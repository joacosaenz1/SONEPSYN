// Recorridos suaves para las animaciones de la marca (los tres puntos que forman la Y).
// Cada punto sigue una curva Catmull-Rom que pasa por sus posiciones, a velocidad pareja
// a lo largo del camino: arranca a la deriva, acelera y frena sin detenerse del todo.

export type Punto = [number, number];

const catmull = (a: Punto, b: Punto, c: Punto, d: Punto, t: number): Punto => {
  const t2 = t * t;
  const t3 = t2 * t;
  const f = (i: 0 | 1) =>
    0.5 * (2 * b[i] + (-a[i] + c[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t2 + (-a[i] + 3 * b[i] - 3 * c[i] + d[i]) * t3);
  return [f(0), f(1)];
};
const suave = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2);
// La parte lineal (12 %) asegura que la velocidad nunca llegue a cero.
const avance = (g: number) => 0.12 * g + 0.88 * suave(g ** 1.6);

interface Opciones {
  /** % de la línea de tiempo en que empieza y termina el recorrido. */
  inicio: number;
  fin: number;
  /** Variable CSS de la unidad en que están las posiciones, ej. «--u». */
  unidad: string;
  muestras?: number;
}

/** Genera @keyframes recorrido-<id> con translate() a lo largo de la curva. */
export function keyframesRecorrido(id: string, pasos: Punto[], { inicio, fin, unidad, muestras = 40 }: Opciones) {
  const pos = ([x, y]: Punto) => `translate(calc(var(${unidad}) * ${x.toFixed(2)}), calc(var(${unidad}) * ${y.toFixed(2)}))`;
  const ext = [pasos[0], ...pasos, pasos[pasos.length - 1]];
  const denso: Punto[] = [];
  for (let s = 0; s < pasos.length - 1; s++) {
    for (let k = 0; k < 30; k++) denso.push(catmull(ext[s], ext[s + 1], ext[s + 2], ext[s + 3], k / 30));
  }
  denso.push(pasos[pasos.length - 1]);
  const largo = [0];
  for (let i = 1; i < denso.length; i++) largo.push(largo[i - 1] + Math.hypot(denso[i][0] - denso[i - 1][0], denso[i][1] - denso[i - 1][1]));
  const total = largo[largo.length - 1];
  const enDistancia = (d: number): Punto => {
    const i = Math.max(1, largo.findIndex((l) => l >= d));
    const f = (d - largo[i - 1]) / (largo[i] - largo[i - 1] || 1);
    return [denso[i - 1][0] + (denso[i][0] - denso[i - 1][0]) * f, denso[i - 1][1] + (denso[i][1] - denso[i - 1][1]) * f];
  };
  const cuadros = [`0%, ${inicio}% { transform: ${pos(pasos[0])}; }`];
  for (let k = 1; k < muestras; k++) {
    const g = k / muestras;
    cuadros.push(`${(inicio + (fin - inicio) * g).toFixed(2)}% { transform: ${pos(enDistancia(avance(g) * total))}; }`);
  }
  cuadros.push(`${fin}%, 100% { transform: ${pos(pasos[pasos.length - 1])}; }`);
  return `@keyframes recorrido-${id} { ${cuadros.join(' ')} }`;
}

/** Forma de gota de cada punto, con la punta hacia el centro de la Y. */
export const gotas = {
  neurologia: { radio: '50% 50% 0 50%', giro: '0deg' },
  psiquiatria: { radio: '0 50% 50% 50%', giro: '45deg' },
  neurocirugia: { radio: '50% 50% 50% 0', giro: '0deg' },
} as const;
