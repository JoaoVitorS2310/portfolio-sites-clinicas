package visao;

import java.awt.BorderLayout;
import java.awt.FlowLayout;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTabbedPane;
import javax.swing.JTable;
import javax.swing.JTextField;
import javax.swing.JLabel;
import javax.swing.border.EmptyBorder;
import javax.swing.table.DefaultTableModel;

import modelo.Especialidade;
import persistencia.RepositorioEspecialidade;
import util.Idioma;
import util.Ui;
import util.ValidationUtils;

/**
 * Janela do cadastro basico de Especialidades (CRUD completo). Possui uma aba de
 * cadastro e uma aba de pesquisa; ao selecionar uma linha na pesquisa os dados
 * sao carregados na aba de cadastro para alterar ou excluir.
 */
public class TelaGerenciarEspecialidades extends JFrame {

    private static final long serialVersionUID = 1L;

    private JTextField tNome;
    private JTextField tDescricao;
    private JTextField tBusca;
    private JTable tabela;
    private DefaultTableModel modelo;
    private JTabbedPane abas;

    private Especialidade especialidadeAtual; // null = nova especialidade
    private List<Especialidade> resultado = new ArrayList<>();
    private final RepositorioEspecialidade repositorio = new RepositorioEspecialidade();

    public TelaGerenciarEspecialidades() {
        setTitle(Idioma.t("esp.titulo"));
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
        tDescricao = new JTextField(30);
        ValidationUtils.aplicarFiltro(tNome, ValidationUtils.regraTexto(100));
        ValidationUtils.aplicarFiltro(tDescricao, ValidationUtils.regraTexto(255));

        JPanel form = new JPanel(new java.awt.GridBagLayout());
        form.setBorder(new EmptyBorder(16, 16, 8, 16));
        Ui.adicionarLinha(form, 0, Idioma.t("esp.nome"), tNome);
        Ui.adicionarLinha(form, 1, Idioma.t("esp.descricao"), tDescricao);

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
        JButton pesquisar = new JButton(Idioma.t("comum.pesquisar"));
        pesquisar.addActionListener(e -> atualizarTabela());
        tBusca.addActionListener(e -> atualizarTabela());
        JButton editar = new JButton(Idioma.t("comum.editar"));
        editar.addActionListener(e -> editar());

        JPanel topo = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 8));
        topo.add(new JLabel(Idioma.t("esp.busca")));
        topo.add(tBusca);
        topo.add(pesquisar);
        topo.add(editar);

        modelo = Ui.modeloTabela(Idioma.t("comum.col.id"), Idioma.t("comum.col.nome"),
                Idioma.t("esp.col.descricao"));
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

    /** Inclui uma nova especialidade ou altera a que esta carregada, validando antes. */
    private void salvarOuAlterar() {
        String nome = tNome.getText().trim();
        if (ValidationUtils.vazio(nome)) {
            Ui.erro(this, Idioma.t("esp.erro.nome"));
            tNome.requestFocus();
            return;
        }
        int idAtual = especialidadeAtual == null ? 0 : especialidadeAtual.getId();
        try {
            if (repositorio.existeNome(nome, idAtual)) {
                Ui.erro(this, Idioma.t("esp.erro.duplicada"));
                return;
            }
            Especialidade e = new Especialidade(idAtual, nome, tDescricao.getText().trim());
            if (especialidadeAtual == null) {
                repositorio.salvar(e);
                Ui.sucesso(this, Idioma.t("comum.incluido"));
            } else {
                repositorio.alterar(e);
                Ui.sucesso(this, Idioma.t("comum.alterado"));
            }
            limpar();
            atualizarTabela();
        } catch (SQLException ex) {
            Ui.erroBanco(this, ex);
        }
    }

    /** Carrega a linha selecionada da pesquisa na aba de cadastro. */
    private void editar() {
        int linha = tabela.getSelectedRow();
        if (linha < 0) {
            Ui.aviso(this, Idioma.t("comum.selecione"));
            return;
        }
        especialidadeAtual = resultado.get(linha);
        tNome.setText(especialidadeAtual.getNome());
        tDescricao.setText(especialidadeAtual.getDescricao());
        abas.setSelectedIndex(0);
    }

    /** Exclui a especialidade carregada, se nenhum medico a estiver usando. */
    private void excluir() {
        if (especialidadeAtual == null) {
            Ui.aviso(this, Idioma.t("comum.nada.excluir"));
            return;
        }
        try {
            int emUso = repositorio.contarMedicos(especialidadeAtual.getId());
            if (emUso > 0) {
                Ui.erro(this, Idioma.t("esp.erro.emuso", emUso));
                return;
            }
            if (Ui.confirmar(this, Idioma.t("comum.confirma.excluir"))) {
                repositorio.excluir(especialidadeAtual.getId());
                Ui.sucesso(this, Idioma.t("comum.excluido"));
                limpar();
                atualizarTabela();
            }
        } catch (SQLException ex) {
            Ui.erroBanco(this, ex);
        }
    }

    /** Refaz a pesquisa pelo texto digitado e preenche a tabela. */
    private void atualizarTabela() {
        try {
            resultado = repositorio.pesquisar(tBusca.getText().trim());
            modelo.setRowCount(0);
            for (Especialidade e : resultado) {
                modelo.addRow(new Object[] { e.getId(), e.getNome(), e.getDescricao() });
            }
        } catch (SQLException ex) {
            Ui.erroBanco(this, ex);
        }
    }

    /** Limpa o formulario e volta ao modo de inclusao. */
    private void limpar() {
        especialidadeAtual = null;
        tNome.setText("");
        tDescricao.setText("");
        tNome.requestFocus();
    }
}
