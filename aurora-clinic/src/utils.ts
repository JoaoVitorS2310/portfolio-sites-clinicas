import content from "../content.json";

export const site = content;

/** Link final de conversão: wa.me com mensagem pré-preenchida. */
export function waLink(message?: string): string {
  const base = `https://wa.me/${site.clinic.whatsapp}`;
  const text = message || site.clinic.whatsappMessage;
  return `${base}?text=${encodeURIComponent(text)}`;
}

/** Só mostra números/afirmações quando o dado foi marcado como verificado. */
export function verified<T extends { value: unknown; verified: boolean }>(
  item: T,
  fallback: string
): string {
  return item.verified ? String(item.value) : fallback;
}

/**
 * Props de imagem com CLS = 0. Para WebP, espera os sufixos -480 e -960
 * gerados por `npm run assets:webp`. SVG é vetorial e não precisa de srcset.
 */
export function imageProps(
  src: string,
  alt: string,
  width: number,
  height: number,
  opts: { eager?: boolean; sizes?: string; cls?: string } = {}
) {
  const isRaster = /\.(webp|avif|jpe?g|png)$/i.test(src);
  const base = src.replace(/\.(webp|avif|jpe?g|png)$/i, "");
  return {
    src,
    alt,
    width,
    height,
    class: opts.cls,
    sizes: opts.sizes,
    srcset: isRaster
      ? `${base}-480.webp 480w, ${base}-960.webp 960w, ${src} 1440w`
      : undefined,
    loading: opts.eager ? ("eager" as const) : ("lazy" as const),
    decoding: (opts.eager ? "sync" : "async") as "sync" | "async",
    ...(opts.eager ? { fetchpriority: "high" as const } : {}),
  };
}

export function hoursToday() {
  const now = new Date();
  const day = now.getDay();
  if (day === 0) return null;
  if (day === 6) return site.clinic.hours[1] ?? site.clinic.hours[0];
  return site.clinic.hours[0];
}
