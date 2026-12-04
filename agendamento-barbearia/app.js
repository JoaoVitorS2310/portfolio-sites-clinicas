const express = require("express");
const session = require("express-session");
const Database = require("better-sqlite3");

const app = express();
const db = new Database("barbearia.db");
const PORT = process.env.PORT || 3000;

// Troque estas variáveis antes de publicar o site.
const ADMIN_PASSWORD = process.env.ADMIN_PASSWORD || "troque-esta-senha";
const SESSION_SECRET = process.env.SESSION_SECRET || "troque-este-segredo";

app.use(express.urlencoded({ extended: false }));

app.use(
  session({
    secret: SESSION_SECRET,
    resave: false,
    saveUninitialized: false,
    cookie: {
      httpOnly: true,
      sameSite: "lax",
      secure: process.env.NODE_ENV === "production"
    }
  })
);

db.exec(`
  CREATE TABLE IF NOT EXISTS agendamentos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    telefone TEXT NOT NULL,
    servico TEXT NOT NULL,
    data TEXT NOT NULL,
    horario TEXT NOT NULL,
    criado_em TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(data, horario)
  )
`);

const servicos = ["Corte", "Barba", "Corte e barba"];

function escapar(texto = "") {
  return String(texto).replace(/[&<>"']/g, caractere => ({
    "&": "&",
    "<": "<",
    ">": ">",
    '"': "&quot;",
    "'": "&#39;"
  }[caractere]));
}

function pagina(titulo, conteudo) {
  return `<!doctype html>
  <html lang="pt-BR">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>${escapar(titulo)} | Barbearia</title>
    <style>
      body {
        font-family: Arial, sans-serif;
        max-width: 760px;
        margin: 40px auto;
        padding: 0 18px;
        background: #f5f5f5;
        color: #222;
      }
      main {
        background: white;
        padding: 24px;
        border-radius: 12px;
        box-shadow: 0 2px 12px #0001;
      }
      input, select, button {
        box-sizing: border-box;
        width: 100%;
        padding: 12px;
        margin: 7px 0 16px;
        font-size: 16px;
      }
      button { cursor: pointer; background: #222; color: white; border: 0; }
      table { width: 100%; border-collapse: collapse; }
      th, td { padding: 10px 6px; border-bottom: 1px solid #ddd; text-align: left; }
      .aviso { padding: 12px; background: #eee; margin: 14px 0; }
      .link { color: #222; }
      @media (max-width: 550px) { body { margin-top: 18px; } }
    </style>
  </head>
  <body><main>${conteudo}</main></body>
  </html>`;
}

function horariosDoDia() {
  const horarios = [];
  for (let minutos = 9 * 60; minutos <= 18 * 60; minutos += 30) {
    const hora = String(Math.floor(minutos / 60)).padStart(2, "0");
    const minuto = String(minutos % 60).padStart(2, "0");
    horarios.push(`${hora}:${minuto}`);
  }
  return horarios;
}

function dataLocalHoje() {
  const hoje = new Date();
  const ano = hoje.getFullYear();
  const mes = String(hoje.getMonth() + 1).padStart(2, "0");
  const dia = String(hoje.getDate()).padStart(2, "0");
  return `${ano}-${mes}-${dia}`;
}

// Página de agendamento para o cliente
app.get("/", (req, res) => {
  const opcoesServicos = servicos
    .map(servico => `<option value="${escapar(servico)}">${escapar(servico)}</option>`)
    .join("");

  const mensagem = req.query.ok
    ? `<p class="aviso">Agendamento realizado! A barbearia já pode ver seu horário.</p>`
    : req.query.erro
      ? `<p class="aviso">${escapar(req.query.erro)}</p>`
      : "";

  res.send(pagina("Agendar horário", `
    <h1>Agende seu horário</h1>
    <p>Preencha os dados para marcar seu atendimento.</p>
    ${mensagem}
    <form method="post" action="/agendar">
      <label>Seu nome</label>
      <input name="nome" maxlength="80" required>

      <label>Telefone</label>
      <input name="telefone" maxlength="30" required>

      <label>Serviço</label>
      <select name="servico" required>${opcoesServicos}</select>

      <label>Dia</label>
      <input type="date" name="data" min="${dataLocalHoje()}" required>

      <label>Horário</label>
      <select name="horario" required>
        <option value="">Escolha um horário</option>
        ${horariosDoDia().map(h => `<option value="${h}">${h}</option>`).join("")}
      </select>

      <button type="submit">Marcar horário</button>
    </form>
    <p><a class="link" href="/admin">Área do dono da barbearia</a></p>
  `));
});

app.post("/agendar", (req, res) => {
  const { nome, telefone, servico, data, horario } = req.body;

  if (
    !nome || !telefone || !servicos.includes(servico) ||
    !data || !horariosDoDia().includes(horario) ||
    data < dataLocalHoje()
  ) {
    return res.redirect("/?erro=" + encodeURIComponent("Confira os dados e escolha uma data e horário válidos."));
  }

  try {
    db.prepare(`
      INSERT INTO agendamentos (nome, telefone, servico, data, horario)
      VALUES (?, ?, ?, ?, ?)
    `).run(nome.trim(), telefone.trim(), servico, data, horario);

    res.redirect("/?ok=1");
  } catch (erro) {
    if (String(erro).includes("UNIQUE")) {
      return res.redirect("/?erro=" + encodeURIComponent("Esse horário já foi reservado. Escolha outro."));
    }
    console.error(erro);
    res.status(500).send("Não foi possível salvar o agendamento.");
  }
});

// Login do dono
app.get("/admin", (req, res) => {
  if (req.session.autenticado) {
    return res.redirect("/painel");
  }

  res.send(pagina("Acesso do dono", `
    <h1>Área do dono</h1>
    <form method="post" action="/admin/login">
      <label>Senha</label>
      <input type="password" name="senha" required>
      <button type="submit">Entrar</button>
    </form>
    <p><a class="link" href="/">Voltar para agendamento</a></p>
  `));
});

app.post("/admin/login", (req, res) => {
  if (req.body.senha === ADMIN_PASSWORD) {
    req.session.autenticado = true;
    return res.redirect("/painel");
  }

  res.status(401).send(pagina("Acesso negado", `
    <h1>Senha incorreta</h1>
    <p><a class="link" href="/admin">Tentar novamente</a></p>
  `));
});

// Painel privado com os agendamentos
app.get("/painel", (req, res) => {
  if (!req.session.autenticado) {
    return res.redirect("/admin");
  }

  const agendamentos = db.prepare(`
    SELECT * FROM agendamentos
    ORDER BY data ASC, horario ASC
  `).all();

  const linhas = agendamentos.length
    ? agendamentos.map(item => `
        <tr>
          <td>${escapar(item.data)}</td>
          <td>${escapar(item.horario)}</td>
          <td>${escapar(item.nome)}</td>
          <td>${escapar(item.telefone)}</td>
          <td>${escapar(item.servico)}</td>
          <td>
            <form method="post" action="/cancelar/${item.id}"
              onsubmit="return confirm('Cancelar este agendamento?')">
              <button type="submit">Cancelar</button>
            </form>
          </td>
        </tr>
      `).join("")
    : `<tr><td colspan="6">Ainda não há agendamentos.</td></tr>`;

  res.send(pagina("Painel de agendamentos", `
    <h1>Agendamentos</h1>
    <p><a class="link" href="/sair">Sair</a> · <a class="link" href="/">Ver página do cliente</a></p>
    <div style="overflow-x:auto">
      <table>
        <thead>
          <tr><th>Data</th><th>Hora</th><th>Cliente</th><th>Telefone</th><th>Serviço</th><th>Ação</th></tr>
        </thead>
        <tbody>${linhas}</tbody>
      </table>
    </div>
  `));
});

app.post("/cancelar/:id", (req, res) => {
  if (!req.session.autenticado) {
    return res.redirect("/admin");
  }

  db.prepare("DELETE FROM agendamentos WHERE id = ?").run(req.params.id);
  res.redirect("/painel");
});

app.get("/sair", (req, res) => {
  req.session.destroy(() => res.redirect("/admin"));
});

app.listen(PORT, () => {
  console.log(`Barbearia disponível em http://localhost:${PORT}`);
});