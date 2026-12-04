# Gerador de sites de demonstração

Script em Python (somente biblioteca padrão) que cria, a partir de um JSON, sites de uma página para clínicas. Foi usado para gerar demonstrações personalizadas em prospecção, com o nome da clínica e o WhatsApp reais nos links.

Cada site gerado é **autocontido**: as fotos viram data URI base64 dentro do HTML. Isso permite enviar um arquivo único ou publicar sem servidor de assets.

## Uso

```powershell
# Um site
python gerar-site-demo.py odonto-slim.json --saida .

# Vários sites de uma vez (o JSON é uma lista)
python gerar-site-demo.py exemplo-lote.json --saida .
```

## Campos do JSON
`nome` e `tipo` (`odontologica`, `dentista` ou `estetica`), `telefone`, `endereco`, `bairro`, `cidade`, `nota`, `avaliacoes`, `foto`, `fotos`, `site_oficial` e `cor_principal`. O telefone vira automaticamente um link `wa.me/55...`.

## Exemplo incluído
`odonto-slim/index.html` — demo gerada a partir de `odonto-slim.json`.

Textos de tratamentos, depoimentos e valores são ilustrativos e identificados como tal na página. Nenhum CRO, depoimento ou preço real é inventado.
