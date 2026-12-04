# Naves Clinic — site de clínica médica

Landing page de uma clínica de saúde com foco em agendamento de consultas. O conteúdo é configurável por um único bloco no fim do arquivo (`window.NAVES_CONFIG`), sem saber JavaScript.

## O que foi feito
- Layout responsivo (mobile-first) com navegação que funciona sem JavaScript (`no-js`).
- Formulário de agendamento com validação de nome, telefone e consentimento (LGPD).
- Envio para WhatsApp com mensagem pré-preenchida ou para e-mail, conforme a configuração.
- Seções: clínica, serviços, equipe, como agendar, contato, dúvidas frequentes e privacidade.
- Aviso explícito para não enviar exames ou dados de saúde pelo formulário.
- Acessibilidade: skip link, `aria-*`, foco visível, alvos de toque adequados, `prefers-reduced-motion`.

## Rodar
É um arquivo único. Abra `index.html` no navegador ou sirva a pasta:

```powershell
python -m http.server 8000 --directory naves-clinic
```

## Configurar
Edite `window.NAVES_CONFIG` no fim de `index.html` com WhatsApp, telefone, e-mail, endereço, horários e links do mapa. Os trechos `[inserir ...]` são marcadores de conteúdo que devem ser preenchidos com dados reais da clínica antes de publicar.
