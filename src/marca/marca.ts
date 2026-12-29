// Punto de acceso único a los elementos de marca: colores, logos, formas y fotos.
// Todo lo que muestra la presentación (y después la web) se lee desde aquí.
import tokens from './tokens.json';

export type Camino = 'actual' | 'a' | 'b';

export interface Color {
  id: string;
  nombre: string;
  hex: string;
  grupo?: string;
}

export const caminos = tokens;

/** Colores de un camino. Sin grupo devuelve la paleta principal (los colores sin grupo). */
export function colores(camino: Camino, grupo?: string): Color[] {
  const lista = tokens[camino].colores as Color[];
  return grupo ? lista.filter((c) => c.grupo === grupo) : lista.filter((c) => !c.grupo);
}

/** Variable CSS de un color: color('b', 'indigo') → var(--b-indigo). */
export function color(camino: Camino, id: string) {
  return `var(--${camino}-${id})`;
}

/** Hoja de estilos con todas las variables de color, generada desde tokens.json. */
export function variablesCSS() {
  const lineas: string[] = [];
  for (const c of tokens.comun.colores) lineas.push(`--${c.id}: ${c.hex};`);
  for (const camino of ['actual', 'a', 'b'] as const) {
    for (const c of tokens[camino].colores) lineas.push(`--${camino}-${c.id}: ${c.hex};`);
  }
  return `:root {\n  ${lineas.join('\n  ')}\n}`;
}

export const especialidades = [
  { id: 'neurologia', nombre: 'Neurología' },
  { id: 'psiquiatria', nombre: 'Psiquiatría' },
  { id: 'neurocirugia', nombre: 'Neurocirugía' },
] as const;

// SVG en texto, para insertarlos en la página y que tomen los colores de las variables CSS.
const svgs = import.meta.glob<string>(['./logos/**/*.svg', './diagramas/**/*.svg', './formas/**/*.svg'], {
  query: '?raw',
  import: 'default',
  eager: true,
});

// URL de los mismos SVG, para usarlos como máscara o imagen.
const urls = import.meta.glob<string>('./formas/**/*.svg', { query: '?url', import: 'default', eager: true });

export function svg(ruta: string): string {
  const contenido = svgs[`./${ruta}.svg`];
  if (!contenido) throw new Error(`No existe el SVG de marca «${ruta}». Disponibles: ${Object.keys(svgs).join(', ')}`);
  return contenido;
}

export function urlForma(ruta: string): string {
  return urls[`./formas/${ruta}.svg`];
}

export function listaSVG(prefijo: string) {
  return Object.keys(svgs)
    .filter((k) => k.startsWith(`./${prefijo}`))
    .map((k) => k.slice(2, -4));
}

// Fotos y capturas (se optimizan con astro:assets).
const imagenes = import.meta.glob<{ default: ImageMetadata }>(
  ['./fotos/*.{jpg,png}', './contexto/**/*.{jpg,png}', './logos/actual/*.png'],
  { eager: true },
);

export function imagen(ruta: string): ImageMetadata {
  const encontrada = Object.entries(imagenes).find(([k]) => k.replace(/\.(jpg|png)$/, '') === `./${ruta}`);
  if (!encontrada) throw new Error(`No existe la imagen de marca «${ruta}».`);
  return encontrada[1].default;
}

/** Color de texto legible sobre un fondo dado (blanco o la tinta indicada). */
export function textoSobre(hex: string, oscuro = '#1e2460') {
  const [r, g, b] = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);
  const lin = (c: number) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
  const l = 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
  return l > 0.35 ? oscuro : '#ffffff';
}

export interface PaletaLogo {
  id: string;
  nombre: string;
  nota?: string;
  elegida?: boolean;
  roles: Record<string, string>;
}

/** Paletas para el logo principal del camino A (tokens.json → a.paletasLogo). */
export const paletasLogoA = (tokens.a as { paletasLogo: PaletaLogo[] }).paletasLogo;

/** Estilo que recolorea un logo con una paleta: --logo-<rol>: var(--<token>). */
export function estiloPaleta(id: string) {
  const p = paletasLogoA.find((x) => x.id === id);
  if (!p) throw new Error(`No existe la paleta de logo «${id}».`);
  return Object.entries(p.roles)
    .map(([rol, token]) => `--logo-${rol}:${token.startsWith('#') ? token : `var(--${token})`}`)
    .join(';');
}
