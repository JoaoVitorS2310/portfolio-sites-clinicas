package visao;

import java.awt.BorderLayout;
import java.awt.FlowLayout;
import java.awt.GridBagLayout;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.sql.SQLException;
import java.text.ParseException;
import java.util.ArrayList;
import java.util.List;

import javax.swing.JButton;
import javax.swing.JComboBox;
import javax.swing.JFormattedTextField;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTabbedPane;
import javax.swing.JTable;
import javax.swing.JTextField;
import javax.swing.border.EmptyBorder;
import javax.swing.table.DefaultTableModel;
import javax.swing.text.MaskFormatter;

import modelo.Especialidade;
import modelo.Medico;
import persistencia.RepositorioEspecialidade;
import persistencia.RepositorioMedico;
import util.Idioma;
import util.Ui;
import util.ValidationUtils;

/**
 * Janela do cadastro intermediario de Medicos (CRUD completo). Relaciona-se com
 * Especialidade por meio de um JComboBox, valida os campos (CRM, CPF, e-mail,
 * valor) e possui pesquisa complexa por Nome, CPF ou CRM em uma tabela.
 */
public class TelaGerenciarMedicos extends JFrame {

    private static final long serialVersionUID = 1L;

    private static final String[] TIPOS_BUSCA = {
        RepositorioMedico.BUSCA_NOME, RepositorioMedico.BUSCA_CPF, RepositorioMedico.BUSCA_CRM };

    private JTextField tNome;
    private JTextField tEmail;
    private JTextField tValor;
    private JTextField tCro; // CRM
    private JFormattedTextField tCpf;
    private JComboBox<Especialidade> comboEsp;

    private JComboBox<String> comboBusca;
    private JTextField tTermo;
    private ValidationUtils.FiltroDocumento filtroBusca;
    private JTable tabela;
    private DefaultTableModel modelo;
    private JTabbedPane abas;

    private Medico medicoAtual; // null = novo medico
    private List<Medico> resultado = new ArrayList<>();
    private final RepositorioMedico repositorio = new RepositorioMedico();
    private final RepositorioEspecialidade repoEspecialidade = new RepositorioEspecialidade();

    public TelaGerenciarMedicos() {
        setTitle(Idioma.t("med.titulo"));
        setDefaultCloseOperation(DISPOSE_ON_CLOSE);
        setSize(860, 500);
        setLocationRelativeTo(null);

        abas = new JTabbedPane();
        abas.addTab(Idioma.t("comum.aba.cadastro"), criarAbaCadastro());
        abas.addTab(Idioma.t("comum.aba.pesquisa"), criarAbaPesquisa());
        abas.addChangeListener(e -> {
            if (abas.getSelectedIndex() == 0) {
                carregarEspecialidades();
            }
        });
        add(abas);

        carregarEspecialidades();
        pesquisar();
    }

    // ---------- montagem da interface ----------

    private JPanel criarAbaCadastro() {
        tNome = new JTextField(30);
        tEmail = new JTextField(30);
        tValor = new JTextField(10);
        tCro = new JTextField(10);
        tCpf = criarCampoCpf();
        comboEsp = new JComboBox<>();

        ValidationUtils.aplicarFiltro(tNome, ValidationUtils.regraTexto(100));
        ValidationUtils.aplicarFiltro(tEmail, ValidationUtils.regraTexto(100));
        ValidationUtils.aplicarFiltro(tValor, ValidationUtils.regraDecimal());
        configurarCampoNumerico(tCro, 7);

        JPanel form = new JPanel(new GridBagLayout());
        form.setBorder(new EmptyBorder(12, 16, 4, 16));
        Ui.adicionarLinha(form, 0, Idioma.t("med.nome"), tNome);
        Ui.adicionarLinha(form, 1, Idioma.t("med.email"), tEmail);
        Ui.adicionarLinha(form, 2, Idioma.t("med.cpf"), tCpf);
        Ui.adicionarLinha(form, 3, Idioma.t("med.crm"), tCro);
        Ui.adicionarLinha(form, 4, Idioma.t("med.valor"), tValor);
        Ui.adicionarLinha(form, 5, Idioma.t("med.especialidade"), comboEsp);

        JButton salvar = new JButton(Idioma.t("comum.salvar"));
        salvar.addActionListener(e -> salvar());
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

    /** Campo de CPF com mascara 000.000.000-00. */
    private JFormattedTextField criarCampoCpf() {
        try {
            MaskFormatter mascara = new MaskFormatter("###.###.###-##");
            mascara.setPlaceholderCharacter('_');
            return new JFormattedTextField(mascara);
        } catch (ParseException e) {
            return new JFormattedTextField();
        }
    }

    private JPanel criarAbaPesquisa() {
        comboBusca = new JComboBox<>(new String[] {
            Idioma.t("med.opcao.nome"), Idioma.t("med.opcao.cpf"), Idioma.t("med.opcao.crm") });
        tTermo = new JTextField(22);
        filtroBusca = ValidationUtils.aplicarFiltro(tTermo, ValidationUtils.regraTexto(100));
        comboBusca.addActionListener(e -> atualizarCampoBusca(TIPOS_BUSCA[comboBusca.getSelectedIndex()]));
        tTermo.addActionListener(e -> pesquisar());

        JButton btnPesquisar = new JButton(Idioma.t("comum.pesquisar"));
        btnPesquisar.addActionListener(e -> pesquisar());
        JButton btnEditar = new JButton(Idioma.t("comum.editar"));
        btnEditar.addActionListener(e -> editar());

        JPanel topo = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 8));
        topo.add(new JLabel(Idioma.t("med.buscarpor")));
        topo.add(comboBusca);
        topo.add(new JLabel(Idioma.t("med.termo")));
        topo.add(tTermo);
        topo.add(btnPesquisar);
        topo.add(btnEditar);

        modelo = Ui.modeloTabela(Idioma.t("comum.col.id"), Idioma.t("med.nome"), Idioma.t("med.cpf"),
                Idioma.t("med.opcao.crm"), Idioma.t("med.col.email"), Idioma.t("med.col.valor"),
                Idioma.t("med.especialidade"));
        tabela = Ui.criarTabela(modelo);
        tabela.getColumnModel().getColumn(0).setMaxWidth(70);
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

    // ---------- regras de campos ----------

    /** Faz o campo aceitar somente digitos, ate o tamanho maximo informado. */
    private void configurarCampoNumerico(JTextField campo, int max) {
        ValidationUtils.aplicarFiltro(campo, ValidationUtils.regraDigitos(max));
    }

    /** Ajusta o campo de pesquisa conforme a opcao: texto livre (nome) ou somente numeros (CPF/CRM). */
    private void atualizarCampoBusca(String tipo) {
        if (RepositorioMedico.BUSCA_CPF.equals(tipo)) {
            filtroBusca.setRegra(ValidationUtils.regraDigitos(11));
        } else if (RepositorioMedico.BUSCA_CRM.equals(tipo)) {
            filtroBusca.setRegra(ValidationUtils.regraDigitos(7));
        } else {
            filtroBusca.setRegra(ValidationUtils.regraTexto(100));
        }
        tTermo.setText("");
    }

    /** Recarrega o combo de especialidades mantendo a selecao atual. */
    private void carregarEspecialidades() {
        try {
            Especialidade selecionada = (Especialidade) comboEsp.getSelectedItem();
            comboEsp.removeAllItems();
            for (Especialidade e : repoEspecialidade.listar()) {
                comboEsp.addItem(e);
                if (selecionada != null && selecionada.getId() == e.getId()) {
                    comboEsp.setSelectedItem(e);
                }
            }
        } catch (SQLException ex) {
            Ui.erroBanco(this, ex);
        }
    }

    // ---------- operacoes do CRUD ----------

    /** Valida o formulario e inclui ou altera o medico. */
    private void salvar() {
        if (comboEsp.getItemCount() == 0) {
            Ui.erro(this, Idioma.t("med.erro.semespecialidade"));
            return;
        }
        String nome = tNome.getText().trim();
        String email = tEmail.getText().trim();
        String cpf = ValidationUtils.somenteDigitos(tCpf.getText());
        Double valor = ValidationUtils.lerValor(tValor.getText());

        if (ValidationUtils.vazio(nome)) { erroCampo("med.erro.nome", tNome); return; }
        if (!ValidationUtils.emailValido(email)) { erroCampo("med.erro.email", tEmail); return; }
        if (!ValidationUtils.cpfValido(cpf)) { erroCampo("med.erro.cpf", tCpf); return; }
        if (!ValidationUtils.crmValido(tCro.getText())) { erroCampo("med.erro.crm", tCro); return; }
        if (valor == null) { erroCampo("med.erro.valor", tValor); return; }
        if (comboEsp.getSelectedItem() == null) { erroCampo("med.erro.especialidade", comboEsp); return; }

        Medico m = new Medico();
        m.setId(medicoAtual == null ? 0 : medicoAtual.getId());
        m.setNome(nome);
        m.setEmail(email);
        m.setCpf(cpf);
        m.setCrm(Integer.parseInt(tCro.getText()));
        m.setValorConsulta(valor);
        m.setEspecialidade((Especialidade) comboEsp.getSelectedItem());
        gravar(m);
    }

    /** Verifica duplicidade (CPF e CRM) e grava no banco. */
    private void gravar(Medico m) {
        try {
            if (repositorio.existeCpf(m.getCpf(), m.getId())) {
                erroCampo("med.erro.cpfduplicado", tCpf);
                return;
            }
            if (repositorio.existeCrm(m.getCrm(), m.getId())) {
                erroCampo("med.erro.crmduplicado", tCro);
                return;
            }
            if (medicoAtual == null) {
                repositorio.salvar(m);
                Ui.sucesso(this, Idioma.t("comum.incluido"));
            } else {
                repositorio.alterar(m);
                Ui.sucesso(this, Idioma.t("comum.alterado"));
            }
            limpar();
            pesquisar();
        } catch (SQLException ex) {
            Ui.erroBanco(this, ex);
        }
    }

    /** Carrega o medico selecionado na tabela para o formulario de cadastro. */
    private void editar() {
        int linha = tabela.getSelectedRow();
        if (linha < 0) {
            Ui.aviso(this, Idioma.t("comum.selecione"));
            return;
        }
        medicoAtual = resultado.get(linha);
        tNome.setText(medicoAtual.getNome());
        tEmail.setText(medicoAtual.getEmail());
        tCpf.setValue(medicoAtual.getCpfFormatado());
        tCro.setText(String.valueOf(medicoAtual.getCrm()));
        tValor.setText(Ui.formatarValor(medicoAtual.getValorConsulta(), false));
        carregarEspecialidades();
        for (int i = 0; i < comboEsp.getItemCount(); i++) {
            if (comboEsp.getItemAt(i).getId() == medicoAtual.getEspecialidade().getId()) {
                comboEsp.setSelectedIndex(i);
            }
        }
        abas.setSelectedIndex(0);
    }

    private void excluir() {
        if (medicoAtual == null) {
            Ui.aviso(this, Idioma.t("comum.nada.excluir"));
            return;
        }
        if (Ui.confirmar(this, Idioma.t("comum.confirma.excluir"))) {
            try {
                repositorio.excluir(medicoAtual.getId());
                Ui.sucesso(this, Idioma.t("comum.excluido"));
                limpar();
                pesquisar();
            } catch (SQLException ex) {
                Ui.erroBanco(this, ex);
            }
        }
    }

    /** Pesquisa complexa: usa a opcao do combo (Nome/CPF/CRM) e o texto digitado (pode ser parcial ou vazio). */
    private void pesquisar() {
        String tipo = TIPOS_BUSCA[comboBusca.getSelectedIndex()];
        String termo = tTermo.getText().trim();
        if (!RepositorioMedico.BUSCA_NOME.equals(tipo) && !termo.matches("\\d*")) {
            Ui.erro(this, Idioma.t(RepositorioMedico.BUSCA_CPF.equals(tipo)
                    ? "med.erro.busca.cpf" : "med.erro.busca.crm"));
            return;
        }
        try {
            resultado = repositorio.pesquisar(tipo, termo);
            atualizarTabela();
        } catch (SQLException ex) {
            Ui.erroBanco(this, ex);
        }
    }

    private void atualizarTabela() {
        modelo.setRowCount(0);
        for (Medico m : resultado) {
            modelo.addRow(new Object[] { m.getId(), m.getNome(), m.getCpfFormatado(), m.getCrm(),
                m.getEmail(), Ui.formatarValor(m.getValorConsulta(), true), m.getEspecialidade().getNome() });
        }
    }

    private void limpar() {
        medicoAtual = null;
        tNome.setText("");
        tEmail.setText("");
        tCpf.setValue(null);
        tCro.setText("");
        tValor.setText("");
        if (comboEsp.getItemCount() > 0) {
            comboEsp.setSelectedIndex(0);
        }
        tNome.requestFocus();
    }

    /** Mostra a mensagem de erro (chave i18n) e coloca o foco no campo com problema. */
    private void erroCampo(String chave, java.awt.Component campo) {
        Ui.erro(this, Idioma.t(chave));
        campo.requestFocus();
    }
}
