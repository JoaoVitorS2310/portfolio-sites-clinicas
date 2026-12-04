package visao;

import java.awt.BorderLayout;
import java.awt.FlowLayout;
import java.awt.GridBagLayout;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

import javax.swing.JButton;
import javax.swing.JCheckBox;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JPasswordField;
import javax.swing.JScrollPane;
import javax.swing.JTabbedPane;
import javax.swing.JTable;
import javax.swing.JTextField;
import javax.swing.border.EmptyBorder;
import javax.swing.table.DefaultTableModel;

import modelo.Usuario;
import persistencia.RepositorioUsuario;
import util.Idioma;
import util.Ui;
import util.ValidationUtils;

/**
 * Janela de cadastro de usuarios do sistema (CRUD). A senha e gravada como hash
 * SHA2 pelo banco e nunca aparece na pesquisa. Usa abas de cadastro e pesquisa.
 */
public class TelaGerenciarUsuarios extends JFrame {

    private static final long serialVersionUID = 1L;
    private static final Pattern LOGIN_VALIDO = Pattern.compile("[A-Za-z0-9_]{3,30}");

    private JTextField tNome;
    private JTextField tUsername;
    private JPasswordField tSenha;
    private JCheckBox chkAtivo;
    private JTextField tBusca;
    private JTable tabela;
    private DefaultTableModel modelo;
    private JTabbedPane abas;

    private Usuario usuarioAtual; // null = novo usuario
    private List<Usuario> resultado = new ArrayList<>();
    private final String usuarioLogado;
    private final RepositorioUsuario repositorio = new RepositorioUsuario();

    public TelaGerenciarUsuarios(String usuarioLogado) {
        this.usuarioLogado = usuarioLogado;
        setTitle(Idioma.t("usr.titulo"));
        setDefaultCloseOperation(DISPOSE_ON_CLOSE);
        setSize(720, 460);
        setLocationRelativeTo(null);

        abas = new JTabbedPane();
        abas.addTab(Idioma.t("comum.aba.cadastro"), criarAbaCadastro());
        abas.addTab(Idioma.t("comum.aba.pesquisa"), criarAbaPesquisa());
        add(abas);
        atualizarTabela();
    }

    private JPanel criarAbaCadastro() {
        tNome = new JTextField(30);
        tUsername = new JTextField(20);
        tSenha = new JPasswordField(20);
        chkAtivo = new JCheckBox(Idioma.t("usr.ativo"), true);
        ValidationUtils.aplicarFiltro(tNome, ValidationUtils.regraTexto(100));
        ValidationUtils.aplicarFiltro(tUsername, Pattern.compile("[A-Za-z0-9_]{0,30}"));
        ValidationUtils.aplicarFiltro(tSenha, ValidationUtils.regraTexto(50));

        JPanel form = new JPanel(new GridBagLayout());
        form.setBorder(new EmptyBorder(16, 16, 8, 16));
        Ui.adicionarLinha(form, 0, Idioma.t("usr.nome"), tNome);
        Ui.adicionarLinha(form, 1, Idioma.t("usr.username"), tUsername);
        Ui.adicionarLinha(form, 2, Idioma.t("usr.senha"), tSenha);
        Ui.adicionarLinha(form, 3, "", chkAtivo);
        Ui.adicionarLinha(form, 4, "", new JLabel(Idioma.t("usr.dica.senha")));

        JButton salvar = new JButton(Idioma.t("comum.salvar"));
        salvar.addActionListener(e -> salvarOuAlterar());
        JButton novo = new JButton(Idioma.t("comum.novo"));
        novo.addActionListener(e -> limpar());
        JButton excluir = new JButton(Idioma.t("comum.excluir"));
        excluir.addActionListener(e -> excluir());

        JPanel botoes = new JPanel(new FlowLayout(FlowLayout.CENTER, 10, 10));
        botoes.add(salvar);
        botoes.add(novo);
        botoes.add(excluir);

        JPanel aba = new JPanel(new BorderLayout());
        aba.add(form, BorderLayout.NORTH);
        aba.add(botoes, BorderLayout.CENTER);
        return aba;
    }

    private JPanel criarAbaPesquisa() {
        tBusca = new JTextField(25);
        ValidationUtils.aplicarFiltro(tBusca, ValidationUtils.regraTexto(100));
        tBusca.addActionListener(e -> atualizarTabela());
        JButton pesquisar = new JButton(Idioma.t("comum.pesquisar"));
        pesquisar.addActionListener(e -> atualizarTabela());
        JButton editar = new JButton(Idioma.t("comum.editar"));
        editar.addActionListener(e -> editar());

        JPanel topo = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 8));
        topo.add(new JLabel(Idioma.t("usr.busca")));
        topo.add(tBusca);
        topo.add(pesquisar);
        topo.add(editar);

        modelo = Ui.modeloTabela(Idioma.t("comum.col.id"), Idioma.t("comum.col.nome"),
                Idioma.t("login.usuario"), Idioma.t("usr.col.ativo"));
        tabela = Ui.criarTabela(modelo);
        tabela.getColumnModel().getColumn(0).setMaxWidth(80);
        tabela.addMouseListener(new MouseAdapter() {
            @Override
            public void mouseClicked(MouseEvent e) {
                if (e.getClickCount() == 2) {
                    editar();
                }
            }
        });

        JPanel aba = new JPanel(new BorderLayout());
        aba.add(topo, BorderLayout.NORTH);
        aba.add(new JScrollPane(tabela), BorderLayout.CENTER);
        return aba;
    }

    /** Valida os campos e inclui ou altera o usuario. */
    private void salvarOuAlterar() {
        String nome = tNome.getText().trim();
        String username = tUsername.getText().trim();
        String senha = new String(tSenha.getPassword());
        boolean novo = usuarioAtual == null;

        if (ValidationUtils.vazio(nome)) { Ui.erro(this, Idioma.t("usr.erro.nome")); return; }
        if (!LOGIN_VALIDO.matcher(username).matches()) { Ui.erro(this, Idioma.t("usr.erro.username")); return; }
        if ((novo || !senha.isEmpty()) && senha.length() < 4) { Ui.erro(this, Idioma.t("usr.erro.senha")); return; }

        Usuario u = new Usuario(novo ? 0 : usuarioAtual.getId(), nome, username, chkAtivo.isSelected());
        u.setSenha(senha);
        try {
            if (repositorio.existeUsername(username, u.getId())) {
                Ui.erro(this, Idioma.t("usr.erro.duplicado"));
                return;
            }
            if (novo) {
                repositorio.salvar(u);
                Ui.sucesso(this, Idioma.t("comum.incluido"));
            } else {
                repositorio.alterar(u);
                Ui.sucesso(this, Idioma.t("comum.alterado"));
            }
            limpar();
            atualizarTabela();
        } catch (SQLException ex) {
            Ui.erroBanco(this, ex);
        }
    }

    private void editar() {
        int linha = tabela.getSelectedRow();
        if (linha < 0) {
            Ui.aviso(this, Idioma.t("comum.selecione"));
            return;
        }
        usuarioAtual = resultado.get(linha);
        tNome.setText(usuarioAtual.getNome());
        tUsername.setText(usuarioAtual.getUsername());
        tSenha.setText("");
        chkAtivo.setSelected(usuarioAtual.isAtivo());
        abas.setSelectedIndex(0);
    }

    private void excluir() {
        if (usuarioAtual == null) {
            Ui.aviso(this, Idioma.t("comum.nada.excluir"));
            return;
        }
        if (usuarioAtual.getUsername().equalsIgnoreCase(usuarioLogado)) {
            Ui.erro(this, Idioma.t("usr.erro.proprio"));
            return;
        }
        if (Ui.confirmar(this, Idioma.t("comum.confirma.excluir"))) {
            try {
                repositorio.excluir(usuarioAtual.getId());
                Ui.sucesso(this, Idioma.t("comum.excluido"));
                limpar();
                atualizarTabela();
            } catch (SQLException ex) {
                Ui.erroBanco(this, ex);
            }
        }
    }

    private void atualizarTabela() {
        try {
            resultado = repositorio.pesquisar(tBusca.getText().trim());
            modelo.setRowCount(0);
            for (Usuario u : resultado) {
                modelo.addRow(new Object[] { u.getId(), u.getNome(), u.getUsername(),
                    u.isAtivo() ? Idioma.t("comum.sim") : Idioma.t("comum.nao") });
            }
        } catch (SQLException ex) {
            Ui.erroBanco(this, ex);
        }
    }

    private void limpar() {
        usuarioAtual = null;
        tNome.setText("");
        tUsername.setText("");
        tSenha.setText("");
        chkAtivo.setSelected(true);
        tNome.requestFocus();
    }
}
