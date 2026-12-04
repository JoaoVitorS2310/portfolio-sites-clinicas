# Clínica Aurora — template de site odontológico

Site de demonstração premium, mobile-first, com **duas direções visuais no mesmo código**. Tudo que muda de uma clínica para outra está em `content.json`, nos tokens e em `public/images/`.

**Preview publicado (temporário):** https://consequently-lady-cant-brussels.trycloudflare.com — túnel Cloudflare apontando para o `dist/` servido localmente. Para um link permanente, publique `dist/` na Vercel/Cloudflare Pages (seção 7).

- **Tema B "Bold"** (padrão): azul, verde-limão, dente-monumento restaurado por mini-equipe em camadas vetoriais independentes.
- **Tema A "Calmo"**: serifada elegante, foto com `clip-path`, sem loops.

Troque `content.json → "theme": "calm"` e pronto. Nenhum componente muda.

---

## 1. Rodar

```powershell
cd aurora-clinic
npm install
npm run dev       # http://localhost:4321
npm run build     # gera dist/ (Astro, export estático)
npm run preview
```

> **Nota sobre este ambiente:** aqui os binários nativos (`esbuild`, `rolldown`, `satteri`, `sharp`) são bloqueados por política de controle de aplicativo, então `npm run build` falha. Use o gerador equivalente, que produz o mesmo `dist/` a partir dos mesmos arquivos:
>
> ```powershell
> python tools/build_static.py
> python -m http.server 4173 --directory dist
> ```
>
> O `dist/` entregue foi gerado assim. Em qualquer máquina sem essa política, prefira `npm run build`.

---

## 2. Duplicar para uma nova clínica em menos de 1 hora

1. Copie a pasta `aurora-template/` para `minha-clinica/`.
2. Edite **`content.json`**:
   - `theme` (`bold` ou `calm`);
   - `clinic` (nome, WhatsApp, endereço, CRO, horários, maps);
   - `hero.lines` (3 linhas curtas), `hero.subtitle`, CTAs;
   - `treatments`, `team`, `testimonials`, `firstVisit`, `location`, `finalCta`, `footer`;
   - `stats` — preencha o dado real e mude `verified: false → true` para liberar números e contagem;
   - `demo.active: false` ao publicar.
3. Troque os assets em `public/images/` mantendo os mesmos nomes (ou atualize os caminhos no JSON).
4. Ajuste as cores em `src/styles/tokens.css` (ou use `content.json → tokens` como folha de referência) e as fontes em `base.css`.
5. Rode `npm run build`, publique `dist/` na Vercel/Cloudflare Pages.

**Checklist de 5 minutos:** trocar nome/logo · WhatsApp (4 lugares: header, hero, final, flutuante — todos vêm de `clinic.whatsapp`) · endereço e link do Maps · CRO do responsável técnico · fotos · `demo.active = false`.

### Contrato de assets

| Pasta | Arquivos esperados | Formato |
|---|---|---|
| `images/hero/` | `tooth`, `scaffold`, `worker-1..3`, `tools`, `particles`, `shadow`, `happy-person`, `clinic-interior`, `og` | SVG (master) / WebP com alpha |
| `images/avatars/` | `avatar-1..3` | SVG/WebP 96–192px |
| `images/team/` | `team-1..3` | SVG/WebP 4:5 |
| `images/before-after/` | `before`, `after` | SVG/WebP 16:9 |
| `images/treatments/` | `implante`, `lentes`, `clareamento`, `ortodontia`, `limpeza`, `urgencia` | SVG/WebP 1:1 |

`python tools/generate_assets.py` recria todos os SVGs originais. `npm run assets:webp` gera WebP com sufixos `-480`/`-960` para `srcset` (em máquinas que permitem `sharp`). **Os SVGs são vetoriais e já são menores que WebP para essas ilustrações** — o fallback estático usa SVGs sem perda.

Para substituir a cena por camadas 3D/WebP: exporte cada peça com fundo transparente, mantenha o mesmo `viewBox` quadrado e o mesmo nome de arquivo. Cada camada é um `<img>` independente (`data-layer`), com parallax e stagger próprios.

---

## 3. O que é configurável

- `content.json` — todo texto, dados, links, horários, tema e caminhos de imagem.
- `src/styles/tokens.css` — cores, fontes, raios, espaçamento, easing e durações. Variáveis CSS por `data-theme`.
- `src/styles/sections.css` — layout das 11 seções (grid de 12 colunas).
- `src/styles/motion.css` — keyframes, cursor, botão flutuante e estados iniciais.
- `src/scripts/main.js` — motion e interações (GSAP + ScrollTrigger + Lenis quando disponíveis; WAAPI/IntersectionObserver como fallback).

Não há texto de conteúdo hardcoded nos componentes Astro.

---

## 4. Motion e acessibilidade

- entrada do hero ≈ 2,1s; só `transform` e `opacity` são animados (exceto `clip-path` na abertura da foto do Tema A e no slider, que são interações funcionais);
- easing padrão `cubic-bezier(0.22, 1, 0.36, 1)`; giro do selo é o único `linear`;
- `prefers-reduced-motion: reduce` desliga parallax, pinning, marquee, loops e contagem, mantendo fades e conteúdo estático;
- foco visível, alvos ≥ 44px, labels no slider e no carrossel, `alt` real, navegação por teclado;
- branco sobre `--primary` (#2F6DB8) = 5,25:1 (AA). Azul `#6BA3DC` é usado apenas como superfície com texto escuro (7,9:1).

### Analytics

Eventos disparados via `window.dataLayer.push` e `aurora:analytics`:
`whatsapp_click` (header/hero/final/flutuante/formulário), `treatments_view` (scroll até Tratamentos), `map_open` (botão Como chegar).

---

## 5. Compliance (leia antes de publicar)

- O demo usa **dados ilustrativos**. Números só aparecem quando `verified: true` no `content.json`; o cartão do hero mostra um CTA neutro enquanto não há dado real.
- **Não invente** "98% de pacientes fiéis", "+2k pacientes", CRO, depoimentos ou preços.
- Antes/depois e fotos de pacientes só com **autorização escrita (LGPD)** e dentro das regras de publicidade do **CFO/CRO**. O texto de disclaimer está em `content.json → beforeAfter.disclaimer`.
- Exiba sempre o **CRO do responsável técnico** (`footer.responsible`).
- Remova o banner de demonstração (`demo.active: false`) apenas após substituir todos os dados ilustrativos.

---

## 6. Estrutura

```
content.json
src/
  layouts/BaseLayout.astro
  pages/index.astro
  components/  Header · Hero · Seal · TrustMarquee · Treatments · BeforeAfter ·
               FirstVisit · Team · Testimonials · Location · FinalCta · Footer ·
               FloatingWhatsApp · Cursor
  styles/      tokens.css · base.css · sections.css · motion.css
  scripts/     main.js
  utils.ts
public/
  images/  fonts/  favicon.svg
tools/
  generate_assets.py   # SVGs originais
  rasterize.mjs        # WebP + srcset
  build_static.py      # fallback sem bundler nativo
dist/                  # site estático pronto para publicar
```

---

## 7. Publicação

Arraste `dist/` para **Cloudflare Pages** ou faça deploy da pasta com Vercel (framework: Astro, output: Static). Sem API keys: o mapa é SVG estilizado, não Google Maps JS.
