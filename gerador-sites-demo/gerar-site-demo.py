#!/usr/bin/env python3
r"""Gerador de sites de demonstração para clínicas (somente stdlib).

Entrada: um JSON com um objeto de clínica OU uma lista de objetos.
Saída:   D:\OpenCode\demo-sites\<slug>\index.html para cada clínica.

O HTML gerado é autocontido: fotos são incorporadas como data URI base64.
Textos, CRO, profissionais, depoimentos e preços do modelo são tratados
como ilustrativos — nenhum dado profissional é inventado.

Uso:
    python gerar-site-demo.py dados.json
    python gerar-site-demo.py lote.json --saida D:\OpenCode\demo-sites
"""

from __future__ import annotations

import argparse
import base64
import colorsys
import hashlib
import html
import json
import mimetypes
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import quote_plus

MODELO_PADRAO = Path(r"C:\Users\Joao Vitor\Documents\index.html")
SAIDA_PADRAO = Path(r"D:\OpenCode\demo-sites")
AVISO = "Demonstração — textos, fotos, cores e valores podem ser alterados."
TIPOS = {"odontologica", "estetica", "dentista"}


# --------------------------------------------------------------------------- #
# utilitários
# --------------------------------------------------------------------------- #
def esc(valor: object) -> str:
    return html.escape(str(valor), quote=True)


def js(valor: object) -> str:
    return json.dumps(str(valor), ensure_ascii=False)


def slugify(nome: str) -> str:
    base = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", base.lower()).strip("-")
    return slug or "clinica"


def digitos(valor: object) -> str:
    return re.sub(r"\D", "", str(valor or ""))


def numero_whatsapp(valor: object) -> str:
    """Normaliza para 55 + DDD + número (formato aceito por wa.me)."""
    d = digitos(valor)
    if len(d) == 8:
        raise ValueError("O telefone precisa incluir o DDD.")
    if len(d) in (10, 11):
        return "55" + d
    if len(d) in (12, 13) and d.startswith("55"):
        return d
    raise ValueError(f"Telefone inválido: {valor!r}")


def telefone_formatado(n: str) -> str:
    d = n[2:] if n.startswith("55") and len(n) > 11 else n
    if len(d) == 11:
        return f"({d[:2]}) {d[2:7]}-{d[7:]}"
    if len(d) == 10:
        return f"({d[:2]}) {d[2:6]}-{d[6:]}"
    return n


def nota(valor: object) -> tuple[str, int]:
    texto = str(valor if valor is not None else 5).strip().replace(",", ".")
    casas = len(texto.split(".", 1)[1]) if "." in texto else 0
    try:
        numero = float(texto)
    except ValueError:
        numero, casas = 5.0, 1
    return f"{numero:g}", min(casas, 2)


def avaliacoes(valor: object) -> int:
    d = digitos(valor)
    return int(d) if d else 0


def endereco_completo(dados: dict) -> str:
    """Monta o endereço sem repetir bairro/cidade já presentes no campo."""
    partes = [str(dados.get("endereco") or "").strip(" ,")]
    for campo in ("bairro", "cidade"):
        valor = str(dados.get(campo) or "").strip(" ,")
        if valor and valor.lower() not in " ".join(partes).lower():
            partes.append(valor)
    return ", ".join(p for p in partes if p)


def iniciais(nome: str) -> str:
    palavras = [re.sub(r"\W+", "", p) for p in nome.split()]
    palavras = [p for p in palavras if p]
    if not palavras:
        return "✦"
    if len(palavras) == 1:
        return palavras[0][:2].upper()
    return (palavras[0][0] + palavras[1][0]).upper()


def caminho_imagem(valor: str, base: Path) -> Path | None:
    if not valor:
        return None
    p = Path(valor).expanduser()
    if not p.is_absolute():
        candidato = base / p
        p = candidato if candidato.is_file() else Path.cwd() / p
    return p.resolve()


def dados_imagem(caminho: Path | None) -> tuple[str, str] | None:
    if caminho is None or not caminho.is_file():
        return None
    bruto = caminho.read_bytes()
    if bruto[:3] == b"\xff\xd8\xff":
        mime = "image/jpeg"
    elif bruto[:8] == b"\x89PNG\r\n\x1a\n":
        mime = "image/png"
    elif bruto[:4] == b"RIFF" and bruto[8:12] == b"WEBP":
        mime = "image/webp"
    elif bruto[:4] == b"GIF8":
        mime = "image/gif"
    else:
        mime = mimetypes.guess_type(caminho.name)[0] or "image/jpeg"
    return mime, base64.b64encode(bruto).decode("ascii")


def uri(imagem: tuple[str, str] | None) -> str | None:
    return f"data:{imagem[0]};base64,{imagem[1]}" if imagem else None


def luminancia(rgb: tuple[float, float, float]) -> float:
    def canal(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (canal(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def cor_da_foto(bruto: bytes) -> str:
    """Deriva uma cor determinística e legível a partir dos bytes da foto."""
    h = hashlib.blake2b(bruto, digest_size=8).digest()
    matiz = h[0] / 255
    saturacao = 0.32 + (h[1] / 255) * 0.10
    clareza = 0.34 + (h[2] / 255) * 0.04
    rgb = colorsys.hls_to_rgb(matiz, clareza, saturacao)
    while 1.05 / (luminancia(rgb) + 0.05) < 4.5 and clareza > 0.12:
        clareza -= 0.02
        rgb = colorsys.hls_to_rgb(matiz, clareza, saturacao)
    return "#" + "".join(f"{round(c * 255):02x}" for c in rgb)


def misturar(cor: str, quantidade: float) -> str:
    """Mistura com branco (q > 0) ou preto (q < 0)."""
    h = cor.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6 or re.fullmatch(r"[0-9a-fA-F]{6}", h) is None:
        return "#1f6f6b"
    alvo = 255 if quantidade > 0 else 0
    q = abs(quantidade)
    return "#" + "".join(
        f"{round(int(h[i:i+2], 16) + (alvo - int(h[i:i+2], 16)) * q):02x}"
        for i in (0, 2, 4)
    )


def trocar(texto: str, antigo: str, novo: str, etiqueta: str) -> str:
    if antigo not in texto:
        raise ValueError(f"Trecho não encontrado no modelo ({etiqueta}): {antigo[:80]!r}")
    if texto.count(antigo) != 1:
        raise ValueError(f"Trecho ambíguo no modelo ({etiqueta}): {antigo[:80]!r}")
    return texto.replace(antigo, novo, 1)


def trocar_todos(texto: str, antigo: str, novo: str, etiqueta: str) -> str:
    if antigo not in texto:
        raise ValueError(f"Trecho não encontrado no modelo ({etiqueta}): {antigo[:80]!r}")
    return texto.replace(antigo, novo)


# --------------------------------------------------------------------------- #
# conteúdo alternativo para estética
# --------------------------------------------------------------------------- #
T_ODONTO = """const T=[
["Lentes de porcelana","Finas e naturais, planejadas para harmonizar cor, formato e proporção com o seu rosto.",["Planejamento digital do sorriso","Mock-up para aprovar antes","Ajuste fino e acompanhamento"]],
["Clareamento","Em consultório ou em casa, com acompanhamento e atenção à saúde dos dentes.",["Avaliação personalizada","Sessão acompanhada","Orientações de manutenção"]],
["Implantes","Planejamento individual para voltar a mastigar e sorrir com segurança.",["Avaliação por imagem","Plano por etapas","Acompanhamento pós-cirúrgico"]],
["Ortodontia","Aparelhos e alinhadores, com acompanhamento a cada etapa.",["Aparelho fixo ou alinhadores","Controle periódico","Contenção ao final"]],
["Odontopediatria","Um primeiro contato tranquilo e leve para crianças e famílias.",["Ambiente acolhedor","Ritmo da criança","Orientação aos pais"]],
["Prevenção","Limpeza, avaliação e orientação para manter a saúde bucal em dia.",["Limpeza profissional","Avaliação periódica","Orientação de higiene"]]];"""

T_ESTETICA = """const T=[
["Harmonização facial","Planejamento individual para realçar traços e proporções com resultado natural.",["Avaliação do rosto","Proposta por etapas","Acompanhamento do resultado"]],
["Tratamentos faciais","Cuidados para pele, textura, hidratação e luminosidade.",["Análise da pele","Protocolo personalizado","Orientações de manutenção"]],
["Procedimentos corporais","Recursos para contorno, firmeza e bem-estar.",["Avaliação individual","Plano por etapas","Acompanhamento"]],
["Preenchimento","Planejamento cuidadoso, com foco em harmonia e naturalidade.",["Conversa sobre objetivos","Marcagem e aprovação","Revisão programada"]],
["Avaliação estética","Um primeiro contato para entender o que você busca.",["Escuta e objetivos","Possibilidades explicadas","Sem compromisso"]],
["Cuidados contínuos","Orientações para manter a beleza e a saúde da pele.",["Rotina sugerida","Controle periódico","Ajustes quando necessários"]]];"""

S_ODONTO = """const S=[["Avaliação geral","Primeiro contato e diagnóstico"],["Lentes de porcelana","Estética e harmonia"],["Clareamento","Mais luminosidade"],["Implantes","Reabilitar e sorrir"],["Ortodontia","Alinhadores e aparelhos"],["Odontopediatria","Crianças e famílias"],["Prevenção","Limpeza e acompanhamento"],["Dor ou urgência","Atendimento prioritário"]];"""

S_ESTETICA = """const S=[["Avaliação estética","Primeiro contato"],["Harmonização facial","Traços e proporções"],["Tratamentos faciais","Pele e luminosidade"],["Procedimentos corporais","Contorno e bem-estar"],["Preenchimento","Resultado natural"],["Cuidados contínuos","Manutenção"],["Dúvidas gerais","Fale com a equipe"]];"""

DEPOIMENTOS_ESTETICA = [
    ("Eu estava adiando há anos. Fui recebida com tanta calma que finalmente cuidei da minha imagem.", "Avaliação estética"),
    ("Gostei de entender cada etapa antes de escolher como seguir. Nada foi decidido às pressas.", "Harmonização facial"),
    ("Saí dali me sentindo melhor comigo mesma. Isso diz tudo.", "Tratamentos faciais"),
    ("O plano foi explicado com clareza, incluindo etapas e valores. Confiança desde o primeiro contato.", "Procedimentos corporais"),
]

SLIDES_ODONTO = [
    '<div class="slide on"><span class="stars">★★★★★</span><q>Eu estava adiando há anos. Fui recebida com tanta calma que finalmente consegui cuidar do meu sorriso.</q><span>Mariana C. · Lentes de porcelana</span></div>',
    '<div class="slide"><span class="stars">★★★★★</span><q>Gostei de entender cada etapa antes de escolher como seguir. Nada foi decidido às pressas.</q><span>João P. · Avaliação e clareamento</span></div>',
    '<div class="slide"><span class="stars">★★★★★</span><q>Levei minha filha com medo e ela saiu pedindo para voltar. Isso diz tudo.</q><span>Camila R. · Odontopediatria</span></div>',
    '<div class="slide"><span class="stars">★★★★★</span><q>O plano foi explicado com clareza, incluindo valores e prazos. Confiança desde o primeiro contato.</q><span>Rafael M. · Implantes</span></div>',
]

FAQ_ESTETICA = """    <details><summary>É minha primeira vez com procedimentos estéticos. Vocês podem me ajudar?</summary><p>Sim. O atendimento começa com uma conversa e cada etapa é explicada com calma. Você pode combinar pausas quando precisar.</p></details>
    <details><summary>Preciso decidir o procedimento no primeiro atendimento?</summary><p>Não. A avaliação serve para entender suas expectativas e apresentar possibilidades. Você decide depois, com tranquilidade.</p></details>
    <details><summary>Quais formas de pagamento vocês aceitam?</summary><p>Formas de pagamento e eventuais convênios são informados diretamente pela clínica pelo WhatsApp.</p></details>
    <details><summary>Como sei qual procedimento é indicado para mim?</summary><p>Depende de avaliação individual. A equipe analisa suas características e indica as alternativas cabíveis.</p></details>
    <details><summary>Os resultados são permanentes?</summary><p>Cada procedimento tem uma duração diferente e depende de cuidados e acompanhamento. Isso é explicado antes de você decidir.</p></details>"""


# --------------------------------------------------------------------------- #
# geração
# --------------------------------------------------------------------------- #
def gerar_html(dados: dict, modelo: Path) -> tuple[str, str]:
    for campo in ("nome", "tipo", "telefone", "endereco"):
        if not str(dados.get(campo) or "").strip():
            raise ValueError(f"Campo obrigatório ausente: {campo}")

    tipo = str(dados["tipo"]).strip().lower()
    if tipo not in TIPOS:
        raise ValueError(f"tipo deve ser um de: {', '.join(sorted(TIPOS))}")

    estetica = tipo == "estetica"
    nome = str(dados["nome"]).strip()
    cidade = str(dados.get("cidade") or "").strip() or "Goiânia"
    endereco = endereco_completo(dados)
    phone = numero_whatsapp(dados["telefone"])
    phone_fmt = telefone_formatado(phone)
    nota_str, casas = nota(dados.get("nota"))
    nota_exibicao = f"{float(nota_str):.{casas}f}".replace(".", ",") if casas else nota_str
    total_avaliacoes = avaliacoes(dados.get("avaliacoes"))
    aval_str = f"{total_avaliacoes:,}".replace(",", ".")
    qtd_estrelas = max(1, min(5, round(float(nota_str))))
    estrelas = "★" * qtd_estrelas + "☆" * (5 - qtd_estrelas)
    slug = slugify(nome)

    site = str(dados.get("site_oficial") or "").strip()
    if site and not re.match(r"^https?://", site, re.I):
        site = "https://" + site
    if not re.match(r"^https?://[^\s]+$", site, re.I):
        site = ""

    # fotos: campo "fotos" (lista) tem prioridade; "foto" equivale a uma única foto
    caminhos: list[Path] = []
    lista_fotos = dados.get("fotos")
    if isinstance(lista_fotos, list) and lista_fotos:
        for item in lista_fotos:
            p = caminho_imagem(str(item), modelo.parent)
            if p and p.is_file():
                caminhos.append(p)
            else:
                print(f"AVISO [{nome}]: foto não encontrada ({item}).", file=sys.stderr)
    elif dados.get("foto"):
        p = caminho_imagem(str(dados["foto"]), modelo.parent)
        if p and p.is_file():
            caminhos.append(p)
        else:
            print(f"AVISO [{nome}]: foto não encontrada ({p}).", file=sys.stderr)

    imagens = [dados_imagem(p) for p in caminhos]
    imagens = [i for i in imagens if i]
    foto_principal = uri(imagens[0]) if imagens else None

    cor = str(dados.get("cor_principal") or "").strip()
    if cor and not re.fullmatch(r"#[0-9a-fA-F]{6}", cor):
        raise ValueError(f"cor_principal deve ser hex (#RRGGBB): {cor!r}")
    if not cor and imagens and caminhos:
        cor = cor_da_foto(caminhos[0].read_bytes())  # derivada da primeira foto

    t = modelo.read_text(encoding="utf-8")

    # --- cabeçalho ----------------------------------------------------------- #
    t = trocar(t, "<title>Aurora Odontologia · Goiânia</title>", f"<title>{esc(nome)} · {esc(cidade)}</title>", "title")
    descricao = (
        f"{nome} · Estética facial e corporal em {cidade}. Agende pelo WhatsApp."
        if estetica
        else f"{nome} · Odontologia em {cidade}. Atendimento com acolhimento e agendamento pelo WhatsApp."
    )
    t = trocar(
        t,
        '<meta name="description" content="Odontologia com acolhimento, tecnologia digital e planos claros em Goiânia.">',
        f'<meta name="description" content="{esc(descricao)}">',
        "description",
    )
    logo = iniciais(nome) if estetica else nome.split()[0]
    t = trocar(
        t,
        '<a href="#inicio" class="logo">Aurora<span>.</span></a>',
        f'<a href="#inicio" class="logo">{esc(logo)}<span>.</span></a>',
        "logo",
    )

    # --- navegação / botões / âncoras ---------------------------------------- #
    if estetica:
        t = trocar(
            t,
            '<a href="#sorriso">Antes e depois</a><a href="#tratamentos">Tratamentos</a><a href="#clinica">Consulta</a><a href="#investimento">Valores</a><a href="#equipe">Equipe</a>',
            '<a href="#resultados">Antes e depois</a><a href="#procedimentos">Procedimentos</a><a href="#clinica">Atendimento</a><a href="#investimento">Valores</a><a href="#equipe">Equipe</a>',
            "nav",
        )
        t = trocar_todos(t, 'href="#sorriso"', 'href="#resultados"', "âncora resultados")
        t = trocar(t, '<section id="sorriso">', '<section id="resultados">', "seção resultados")
        t = trocar(t, '<section id="tratamentos">', '<section id="procedimentos">', "seção procedimentos")
        t = trocar_todos(t, ">Agendar avaliação", ">Agendar atendimento", "botões agendar")
        t = trocar(t, 'let step=1,svc="Avaliação geral",per="Manhã";', 'let step=1,svc="Avaliação estética",per="Manhã";', "svc inicial")
        t = trocar(t, 'pick(v||"Avaliação geral")', 'pick(v||"Avaliação estética")', "svc fallback")

    # --- hero ---------------------------------------------------------------- #
    eyebrow = f"Estética facial e corporal · {cidade}" if estetica else f"Odontologia com acolhimento · {cidade}"
    t = trocar(t, '<span class="eyebrow rv">Odontologia com acolhimento · Goiânia</span>', f'<span class="eyebrow rv">{esc(eyebrow)}</span>', "hero eyebrow")
    titulo = (
        "Sinta-se bem com a sua <em>beleza</em>, no seu ritmo."
        if estetica
        else "Um sorriso saudável, <em>sem medo</em> e no seu ritmo."
    )
    subtitulo = (
        "Cada etapa explicada com calma. Você chega com dúvidas e sai mais perto de gostar do que vê no espelho."
        if estetica
        else "Cada etapa explicada com calma. Você chega com dúvidas e sai mais perto de sorrir com confiança."
    )
    t = trocar(t, '<h1 class="rv" style="--d:.1s">Um sorriso saudável, <em>sem medo</em> e no seu ritmo.</h1>', f'<h1 class="rv" style="--d:.1s">{titulo}</h1>', "hero h1")
    t = trocar(t, '<p class="rv" style="--d:.2s">Cada etapa explicada com calma. Você chega com dúvidas e sai mais perto de sorrir com confiança.</p>', f'<p class="rv" style="--d:.2s">{esc(subtitulo)}</p>', "hero p")
    t = trocar(
        t,
        '<div class="rating rv" style="--d:.4s"><span class="stars">★★★★★</span> <b>4,9</b> · +300 avaliações no Google</div>',
        f'<div class="rating rv" style="--d:.4s"><span class="stars">{estrelas}</span> <b>{esc(nota_exibicao)}</b> · {esc(aval_str)} avaliações no Google</div>',
        "rating",
    )
    chip = "✦ Plano claro" if estetica else "🦷 Plano claro"
    img_tag = f'\n    <img class="phot" src="{foto_principal}" alt="Foto de {esc(nome)}">' if foto_principal else ""
    t = trocar(
        t,
        '  <div class="orb rv" id="orb">\n    <div class="chip a">🦷 Plano claro</div>',
        f'  <div class="orb rv" id="orb">{img_tag}\n    <div class="chip a">{chip}</div>',
        "foto no hero",
    )

    # --- estatísticas (sem números inventados) -------------------------------- #
    stats_antigo = """<section class="stats">
  <div class="rv"><b data-n="12" data-s="+">0</b><span>anos cuidando de sorrisos</span></div>
  <div class="rv" style="--d:.1s"><b data-n="8000" data-s="+">0</b><span>sorrisos transformados</span></div>
  <div class="rv" style="--d:.2s"><b data-n="4.9" data-d="1">0</b><span>nota média no Google</span></div>
  <div class="rv" style="--d:.3s"><b data-n="98" data-s="%">0</b><span>recomendariam a Aurora</span></div>
</section>"""
    stats_novo = f"""<section class="stats">
  <div class="rv"><b data-n="{esc(nota_str)}" data-d="{casas}">0</b><span>nota média no Google</span></div>
  <div class="rv" style="--d:.1s"><b data-n="{total_avaliacoes}">0</b><span>avaliações no Google</span></div>
  <div class="rv" style="--d:.2s"><b>↗</b><span>agende pelo WhatsApp</span></div>
  <div class="rv" style="--d:.3s"><b>✦</b><span>textos ilustrativos</span></div>
</section>
<p class="note" style="text-align:center;max-width:none">Nota e avaliações: dados públicos do Google. Os demais textos e valores são ilustrativos.</p>"""
    t = trocar(t, stats_antigo, stats_novo, "stats")

    # --- galeria de fotos (quando houver mais de uma) ------------------------- #
    if len(imagens) > 1:
        figuras = "\n".join(
            f'      <figure><img src="{uri(img)}" alt="Foto {i + 1} de {esc(nome)}" loading="lazy"><figcaption>Registro {i + 1}</figcaption></figure>'
            for i, img in enumerate(imagens[1:], start=1)
        )
        galeria = f'    <div class="galeria rv" aria-label="Fotos da clínica">\n{figuras}\n    </div>\n'
        t = trocar(
            t,
            '  <p class="note">Imagem de demonstração. Cada caso é único; resultados dependem de avaliação profissional.</p>\n',
            '  <p class="note">Imagem de demonstração. Cada caso é único; resultados dependem de avaliação profissional.</p>\n' + galeria,
            "galeria",
        )

    # --- conteúdo específico por tipo ---------------------------------------- #
    if estetica:
        t = trocar(
            t,
            '<span class="eyebrow rv">Lentes de porcelana</span>\n  <h2 class="rv">Do sorriso que você esconde ao que você <em>mostra.</em></h2>',
            '<span class="eyebrow rv">Procedimentos estéticos</span>\n  <h2 class="rv">Do que você esconde ao que você <em>mostra.</em></h2>',
            "resultados título",
        )
        t = trocar(
            t,
            '<span class="eyebrow rv">Cuidado completo</span>\n  <h2 class="rv">Do preventivo ao <em>estético.</em></h2>\n  <p class="lead rv">Escolha um tratamento para conhecer os detalhes.</p>',
            '<span class="eyebrow rv">Cuidado completo</span>\n  <h2 class="rv">Realce a sua <em>beleza.</em></h2>\n  <p class="lead rv">Escolha um procedimento para conhecer os detalhes.</p>',
            "procedimentos título",
        )
        t = trocar(t, "<p>Examinamos sua saúde bucal e explicamos o que observamos.</p>", "<p>Avaliamos pele e traços e explicamos o que observamos.</p>", "etapa 2")
        for i, (citacao, servico) in enumerate(DEPOIMENTOS_ESTETICA):
            antigo = SLIDES_ODONTO[i]
            novo = f'<div class="slide{" on" if i == 0 else ""}"><span class="stars">★★★★★</span><q>{citacao}</q><span>Depoimento ilustrativo · {servico}</span></div>'
            t = trocar(t, antigo, novo, f"depoimento {i + 1}")
        t = trocar(
            t,
            '<label for="sv">Tratamento</label>\n      <select id="sv"><option value="1200" data-u="">Clareamento</option><option value="2500" data-u="dente">Lentes de porcelana</option></select>',
            '<label for="sv">Procedimento</label>\n      <select id="sv"><option value="1200" data-u="">Avaliação estética</option><option value="2500" data-u="dente">Harmonização facial</option></select>',
            "simulador",
        )
        t = trocar(t, '<label for="qty">Dentes: <b id="qv">6</b></label>', '<label for="qty">Sessões: <b id="qv">6</b></label>', "simulador qtd")
        t = trocar(t, "Quero esse tratamento", "Quero esse procedimento", "simulador botão")
        t = trocar(t, '<h3 style="font-size:2rem">Avaliação inicial</h3>', '<h3 style="font-size:2rem">Avaliação estética</h3>', "card avaliação")
        t = trocar(t, '<h2 class="rv">Quem cuida do seu <em>sorriso.</em></h2>', '<h2 class="rv">Quem cuida da sua <em>beleza.</em></h2>', "equipe título")
        t = trocar(
            t,
            '<p style="color:var(--muted);margin-top:8px">Clínica geral e estética dental, com foco em planejamento e resultados naturais.</p>',
            '<p style="color:var(--muted);margin-top:8px">Atendimento em estética facial e corporal, com foco em planejamento e resultados naturais. Texto ilustrativo.</p>',
            "equipe texto",
        )
        t = trocar(t, '<div class="tags"><span>Estética</span><span>Lentes</span><span>Prevenção</span></div>', '<div class="tags"><span>Harmonização</span><span>Facial</span><span>Corporal</span></div>', "equipe tags")
        bloco = re.search(r"    <details>[\s\S]*?</details>\n(?:    <details>[\s\S]*?</details>\n){4}", t)
        if not bloco:
            raise ValueError("Bloco de FAQ não encontrado")
        t = t[: bloco.start()] + FAQ_ESTETICA + "\n" + t[bloco.end() :]
        t = trocar(t, '<h2 class="rv">Vamos conversar sobre o seu <em>sorriso?</em></h2>', '<h2 class="rv">Vamos conversar sobre a sua <em>beleza?</em></h2>', "contato título")
        t = re.sub(r"const T=\[[\s\S]*?\]\];", T_ESTETICA, t, count=1)
        t = re.sub(r"const S=\[[\s\S]*?\]\];", S_ESTETICA, t, count=1)
        t = trocar(t, '"Olá! Gostaria de agendar uma avaliação na Aurora."', js(f"Olá! Gostaria de agendar um atendimento na {nome}."), "mensagem wa.me")
    else:
        t = trocar(
            t,
            "<p>Atendemos convênios (Odontoprev, Bradesco Dental, Unimed e outros) e particulares. Parcelamento e condições são informados na avaliação.</p>",
            "<p>Convênios, formas de pagamento e condições são informados diretamente pela clínica pelo WhatsApp.</p>",
            "faq pagamento",
        )
        t = trocar(t, '"Olá! Gostaria de agendar uma avaliação na Aurora."', js(f"Olá! Gostaria de agendar uma avaliação na {nome}."), "mensagem wa.me")

    # --- equipe e rodapé: nada de profissional/CRO inventado ------------------ #
    t = trocar(t, '<div class="avatar">MA</div>', f'<div class="avatar">{esc(iniciais(nome))}</div>', "avatar")
    t = trocar(
        t,
        '<div><h3 style="font-size:1.7rem">Dra. Marina Aurora</h3><small style="color:var(--muted)">CRO-GO 00000</small>',
        f'<div><h3 style="font-size:1.7rem">{"Equipe de estética" if estetica else "Equipe clínica"}</h3>'
        '<small style="color:var(--muted)">Ilustrativo · substitua pelos dados reais</small>',
        "equipe profissional",
    )
    if not estetica:
        t = trocar(t, '<p style="color:var(--muted);margin-top:8px">Clínica geral e estética dental, com foco em planejamento e resultados naturais.</p>', '<p style="color:var(--muted);margin-top:8px">Atendimento com foco em planejamento, acolhimento e resultados naturais. Texto ilustrativo.</p>', "equipe texto")
    t = trocar(
        t,
        "<footer>© 2026 Aurora Odontologia · Dra. Marina Aurora, CRO-GO 00000 · Feito com cuidado em Goiânia.</footer>",
        f"<footer>© 2026 {esc(nome)} · Site de demonstração com textos ilustrativos · Feito com cuidado em {esc(cidade)}.</footer>",
        "footer",
    )

    # --- contato, mapas e WhatsApp ------------------------------------------- #
    cards = (
        f'<div><b>Endereço</b>{esc(endereco)}</div>\n'
        f'    <div><b>WhatsApp</b><a href="https://wa.me/{phone}">{esc(phone_fmt)}</a></div>\n'
        + (
            f'    <div><b>Site oficial</b><a target="_blank" rel="noopener" href="{esc(site)}">Visitar site ↗</a></div>'
            if site
            else '    <div><b>Contato</b>Fale pelo WhatsApp</div>'
        )
    )
    t = trocar(
        t,
        '<div><b>Endereço</b>Av. T-4, 1000, Setor Bueno, Goiânia – GO</div>\n    <div><b>Horários</b>Seg a sex, 8h às 19h · Sáb, 8h às 12h</div>\n    <div><b>Convênios</b>Odontoprev, Bradesco Dental, Unimed e particular</div>',
        cards,
        "info contato",
    )
    maps = "https://www.google.com/maps/search/?api=1&query=" + quote_plus(endereco)
    t = trocar(
        t,
        'href="https://www.google.com/maps/search/?api=1&query=Av.+T-4,+1000,+Setor+Bueno,+Goiânia"',
        f'href="{esc(maps)}"',
        "maps",
    )
    t = trocar(t, 'const PHONE="5562900000000"; // troque pelo WhatsApp real da clínica', f'const PHONE="{phone}";', "PHONE")

    # --- aviso de demonstração e CSS ----------------------------------------- #
    t = trocar(t, "<body>\n", f'<body>\n<div class="demo-banner" role="note">{esc(AVISO)}</div>\n', "banner")

    css = [
        ".demo-banner{position:fixed;top:0;left:0;right:0;z-index:150;background:#162422;color:#f7f3ec;text-align:center;padding:9px 14px;font:500 .78rem/1.4 Inter,sans-serif;letter-spacing:.01em;box-shadow:0 2px 14px #0003}",
        "#bar{top:36px}",
        "header{top:36px}",
        "html{scroll-padding-top:110px}",
        ".hero{padding-top:150px}",
        ".orb .phot{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;border-radius:inherit;display:block}",
        ".galeria{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin-top:26px}",
        ".galeria figure{margin:0}",
        ".galeria img{width:100%;height:150px;object-fit:cover;border-radius:14px;display:block;box-shadow:0 14px 28px -18px #0005}",
        ".galeria figcaption{color:var(--muted);font-size:.75rem;margin-top:6px}",
        "@media(max-width:600px){.demo-banner{padding:6px 10px;font-size:.7rem}header{top:48px}#bar{top:48px}.hero{padding-top:140px}}",
    ]
    if cor:
        c1 = cor
        c2 = misturar(c1, 0.25)
        css = [
            f":root{{--teal:{c1};--teal2:{c2}}}",
            f".orb{{box-shadow:0 40px 80px -30px {c1}80}}",
            f".opt.on{{border-color:var(--teal);background:{misturar(c1, 0.9)}}}",
            f".ba .after{{background:linear-gradient(135deg,#f7fbfa,{misturar(c2, 0.55)});color:var(--teal)}}",
        ] + css
    t = trocar(t, "</style>", "\n".join(css) + "\n</style>", "css extra")

    # --- validações ---------------------------------------------------------- #
    for proibido in ("Aurora", "5562900000000", "CRO-GO 00000", ">MA</div>", "Av. T-4, 1000, Setor Bueno", "Dra. Marina"):
        if proibido in t:
            raise ValueError(f"Placeholder não substituído: {proibido!r}")
    if AVISO not in t:
        raise ValueError("Aviso de demonstração ausente")
    if foto_principal and foto_principal not in t:
        raise ValueError("Foto principal não incorporada como data URI")
    for img in imagens[1:]:
        if uri(img) not in t:
            raise ValueError("Foto da galeria não incorporada como data URI")
    if f"https://wa.me/{phone}" not in t:
        raise ValueError("Link do WhatsApp ausente")

    return t, slug


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("json", help="JSON com um objeto de clínica ou uma lista de clínicas")
    ap.add_argument("--modelo", type=Path, default=MODELO_PADRAO, help="HTML modelo")
    ap.add_argument("--saida", type=Path, default=SAIDA_PADRAO, help="Pasta raiz de saída")
    args = ap.parse_args(argv)

    modelo = args.modelo.resolve()
    if not modelo.is_file():
        raise ValueError(f"Modelo não encontrado: {modelo}")
    conteudo = json.loads(Path(args.json).read_text(encoding="utf-8"))
    clinicas = conteudo if isinstance(conteudo, list) else [conteudo]
    if not clinicas:
        raise ValueError("A lista de clínicas está vazia.")

    raiz = args.saida.resolve()
    gerados = 0
    for i, dados in enumerate(clinicas, start=1):
        if not isinstance(dados, dict):
            raise ValueError(f"Item {i} do JSON não é um objeto.")
        html_txt, slug = gerar_html(dados, modelo)
        destino = raiz / slug
        destino.mkdir(parents=True, exist_ok=True)
        arquivo = destino / "index.html"
        arquivo.write_text(html_txt, encoding="utf-8")
        print(f"[{i}/{len(clinicas)}] {arquivo} ({arquivo.stat().st_size:,} bytes)")
        gerados += 1
    print(f"Concluído: {gerados} site(s) gerado(s).")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        raise SystemExit(1)
