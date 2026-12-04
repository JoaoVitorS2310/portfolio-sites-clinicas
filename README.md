# Portfólio de projetos — João Vitor Silva Martins

Sites para clínicas e negócios locais, automação de demonstrações e um sistema desktop de gestão médica: páginas responsivas, acessíveis e prontas para publicação estática.

**Demonstrações online:** https://joaovitors2310.github.io/portfolio-sites-clinicas/

## Projetos

| Projeto | Descrição | Stack | Demo | Código |
| --- | --- | --- | --- | --- |
| Naves Clinic | Site de clínica médica com formulário de agendamento validado e envio via WhatsApp/e-mail | HTML, CSS, JS | [Abrir](naves-clinic/index.html) | [Pasta](naves-clinic/) |
| Sistema de Centro de Exames | Sistema desktop com login, CRUDs, validações e internacionalização sobre MySQL | Java, Swing, JDBC, MySQL | — | [Repo próprio](https://github.com/JoaoVitorS2310/sistema-centro-exames) |
| Clínica Aurora (Astro) | Template premium de site odontológico com dois temas, animações e build estático | Astro, CSS, GSAP, Lenis | [Abrir](aurora-clinic/dist/index.html) | [Pasta](aurora-clinic/) |
| Aurora Odontologia | Landing page de campanha em arquivo único, com comparador antes/depois | HTML, CSS, JS | [Abrir](aurora-odontologia/index.html) | [Pasta](aurora-odontologia/) |
| Gerador de sites de demo | Automação em Python que gera sites personalizados para clínicas a partir de JSON | Python (stdlib) | [Exemplo](gerador-sites-demo/odonto-slim/index.html) | [Pasta](gerador-sites-demo/) |
| Protótipos Aurora | Três versões exploratórias de landing page odontológica | HTML, CSS, JS | [Abrir](prototipos-aurora/index.html) | [Pasta](prototipos-aurora/) |
| Agendamento de barbearia | App de reserva de horários com Express, sessões e SQLite | Node.js, Express, SQLite | [Protótipo](agendamento-barbearia/barbearia.html) | [Pasta](agendamento-barbearia/) |

## Destaques técnicos

- **Mobile-first e responsivo** em todos os projetos, com alvos de toque de pelo menos 44 px.
- **Acessibilidade**: navegação por teclado, `aria-*`, foco visível, contraste verificado e respeito a `prefers-reduced-motion`.
- **SEO e compartilhamento**: título, meta description, Open Graph e favicon.
- **Performance**: sites estáticos, SVGs vetoriais, fontes locais e assets com `srcset` quando aplicável.
- **Privacidade**: nenhum dado de saúde é enviado por formulário; conteúdo ilustrativo está sinalizado e não há números, CROs ou depoimentos inventados.
- **Automação**: geração em lote de demonstrações personalizadas a partir de um único JSON.
- **Back-end e banco**: sistema Java em camadas com JDBC, consultas parametrizadas, hash SHA-256 de senhas, validação de CPF/CRM e i18n.

## Rodando localmente

```powershell
# Qualquer site estático (ex.: Naves Clinic)
python -m http.server 8000 --directory naves-clinic

# Template Astro — requer Node 18+
cd aurora-clinic
npm install
npm run dev
```

As demos também funcionam diretamente pelo link do GitHub Pages acima, sem instalação.

## Estrutura

```
index.html                  página inicial do portfólio (GitHub Pages)
naves-clinic/               site de clínica médica
aurora-clinic/              template Astro + dist/ pronto para publicar
aurora-odontologia/         landing page em arquivo único
gerador-sites-demo/         script Python + exemplos + demo gerada
prototipos-aurora/          versões exploratórias
agendamento-barbearia/      app Node/Express + protótipo estático
```

O sistema desktop de gestão de exames médicos (Java Swing + JDBC + MySQL) está em um repositório dedicado, com README técnico próprio: https://github.com/JoaoVitorS2310/sistema-centro-exames

## Aviso

Sites de demonstração: fotos, números e depoimentos são ilustrativos. Substitua por dados reais autorizados (com autorização escrita de imagem e LGPD) antes de qualquer publicação comercial.
