# Agendamento online para barbearia

Aplicação web pequena com Express, sessões e SQLite para reservar horários. Inclui validação contra horários duplicados, escape de HTML e CRUD de agendamentos. `barbearia.html` é o protótipo visual estático da interface.

## Rodar
```powershell
npm install
npm start
```
Depois acesse `http://localhost:3000`. Defina `ADMIN_PASSWORD` e `SESSION_SECRET` por variáveis de ambiente antes de usar fora de localhost.

> Observação: o protótipo estático (`barbearia.html`) funciona no GitHub Pages; a versão com banco (`app.js`) precisa de um servidor Node.
