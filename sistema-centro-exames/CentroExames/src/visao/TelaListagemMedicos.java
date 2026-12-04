package visao;

import java.awt.BorderLayout;
import java.awt.FlowLayout;
import java.sql.SQLException;
import java.util.List;

import javax.swing.ButtonGroup;
import javax.swing.JComboBox;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JRadioButton;
import javax.swing.JScrollPane;
import javax.swing.JTable;
import javax.swing.border.EmptyBorder;
import javax.swing.table.DefaultTableModel;

import modelo.Medico;
import persistencia.RepositorioMedico;
import util.Idioma;
import util.Ui;

/**
 * Janela de listagem de medicos com opcoes de ordenacao: o usuario escolhe o
 * campo (nome, CRM, especialidade ou valor) e o sentido (crescente/decrescente).
 */
public class TelaListagemMedicos extends JFrame {

    private static final long serialVersionUID = 1L;

    /** Chaves usadas pelo repositorio e textos (i18n) das opcoes do combo, na mesma ordem. */
    private static final String[] CAMPOS = { "nome", "crm", "especialidade", "valor" };
    private static final String[] ROTULOS = {
        "lst.campo.nome", "lst.campo.crm", "lst.campo.especialidade", "lst.campo.valor" };

    private JComboBox<String> comboOrdem;
    private JRadioButton rbCrescente;
    private JLabel lblTotal;
    private DefaultTableModel modelo;
    private final RepositorioMedico repositorio = new RepositorioMedico();

    public TelaListagemMedicos() {
        setTitle(Idioma.t("lst.titulo"));
        setDefaultCloseOperation(DISPOSE_ON_CLOSE);
        setSize(900, 480);
        setLocationRelativeTo(null);

        add(criarBarraOrdenacao(), BorderLayout.NORTH);
        add(criarTabelaListagem(), BorderLayout.CENTER);
        lblTotal = new JLabel();
        lblTotal.setBorder(new EmptyBorder(6, 10, 6, 10));
        add(lblTotal, BorderLayout.SOUTH);
        atualizarListagem();
    }

    private JPanel criarBarraOrdenacao() {
        String[] textos = new String[ROTULOS.length];
        for (int i = 0; i < ROTULOS.length; i++) {
            textos[i] = Idioma.t(ROTULOS[i]);
        }
        comboOrdem = new JComboBox<>(textos);
        comboOrdem.addActionListener(e -> atualizarListagem());

        rbCrescente = new JRadioButton(Idioma.t("lst.crescente"), true);
        JRadioButton rbDecrescente = new JRadioButton(Idioma.t("lst.decrescente"));
        ButtonGroup grupo = new ButtonGroup();
        grupo.add(rbCrescente);
        grupo.add(rbDecrescente);
        rbCrescente.addActionListener(e -> atualizarListagem());
        rbDecrescente.addActionListener(e -> atualizarListagem());

        JPanel barra = new JPanel(new FlowLayout(FlowLayout.LEFT, 10, 8));
        barra.add(new JLabel(Idioma.t("lst.ordenarpor")));
        barra.add(comboOrdem);
        barra.add(rbCrescente);
        barra.add(rbDecrescente);
        return barra;
    }

    private JScrollPane criarTabelaListagem() {
        modelo = Ui.modeloTabela(Idioma.t("comum.col.id"), Idioma.t("med.nome"), Idioma.t("med.cpf"),
                Idioma.t("med.opcao.crm"), Idioma.t("med.col.email"), Idioma.t("med.col.valor"),
                Idioma.t("med.especialidade"));
        JTable tabela = Ui.criarTabela(modelo);
        tabela.getColumnModel().getColumn(0).setMaxWidth(70);
        return new JScrollPane(tabela);
    }

    /** Busca os medicos na ordem escolhida e preenche a tabela. */
    private void atualizarListagem() {
        try {
            List<Medico> lista = repositorio.listarOrdenado(
                    CAMPOS[comboOrdem.getSelectedIndex()], rbCrescente.isSelected());
            modelo.setRowCount(0);
            for (Medico m : lista) {
                modelo.addRow(new Object[] { m.getId(), m.getNome(), m.getCpfFormatado(), m.getCrm(),
                    m.getEmail(), Ui.formatarValor(m.getValorConsulta(), true), m.getEspecialidade().getNome() });
            }
            lblTotal.setText(Idioma.t("lst.total", lista.size()));
        } catch (SQLException ex) {
            Ui.erroBanco(this, ex);
        }
    }
}
