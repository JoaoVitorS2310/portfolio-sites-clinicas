package util;

import java.awt.Component;
import java.awt.GridBagConstraints;
import java.awt.Insets;
import java.sql.SQLException;
import java.text.NumberFormat;

import javax.swing.JComponent;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JTable;
import javax.swing.ListSelectionModel;
import javax.swing.table.DefaultTableModel;

/**
 * Funcoes auxiliares de interface reaproveitadas por todas as telas:
 * mensagens padronizadas, criacao de tabelas e montagem de formularios.
 */
public final class Ui {

    private Ui() {
    }

    public static void erro(Component pai, String mensagem) {
        JOptionPane.showMessageDialog(pai, mensagem, Idioma.t("comum.erro"), JOptionPane.ERROR_MESSAGE);
    }

    public static void aviso(Component pai, String mensagem) {
        JOptionPane.showMessageDialog(pai, mensagem, Idioma.t("comum.aviso"), JOptionPane.WARNING_MESSAGE);
    }

    public static void sucesso(Component pai, String mensagem) {
        JOptionPane.showMessageDialog(pai, mensagem, Idioma.t("comum.sucesso"), JOptionPane.INFORMATION_MESSAGE);
    }

    public static boolean confirmar(Component pai, String mensagem) {
        return JOptionPane.showConfirmDialog(pai, mensagem, Idioma.t("comum.confirmacao"),
                JOptionPane.YES_NO_OPTION, JOptionPane.QUESTION_MESSAGE) == JOptionPane.YES_OPTION;
    }

    public static void erroBanco(Component pai, SQLException ex) {
        erro(pai, Idioma.t("comum.erro.banco", ex.getMessage()));
    }

    /** Modelo de tabela somente leitura com as colunas informadas. */
    public static DefaultTableModel modeloTabela(String... colunas) {
        return new DefaultTableModel(colunas, 0) {
            private static final long serialVersionUID = 1L;

            @Override
            public boolean isCellEditable(int linha, int coluna) {
                return false;
            }
        };
    }

    /** Tabela com selecao de uma unica linha. */
    public static JTable criarTabela(DefaultTableModel modelo) {
        JTable tabela = new JTable(modelo);
        tabela.setSelectionMode(ListSelectionModel.SINGLE_SELECTION);
        tabela.setRowHeight(24);
        tabela.setAutoCreateRowSorter(false);
        return tabela;
    }

    /** Adiciona uma linha "rotulo + campo" em um painel com GridBagLayout. */
    public static void adicionarLinha(JPanel painel, int linha, String rotulo, JComponent campo) {
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(6, 8, 6, 8);
        g.gridy = linha;
        g.anchor = GridBagConstraints.WEST;

        g.gridx = 0;
        painel.add(new JLabel(rotulo), g);

        g.gridx = 1;
        g.weightx = 1;
        g.fill = GridBagConstraints.HORIZONTAL;
        painel.add(campo, g);
    }

    /** Formata um valor com 2 casas decimais conforme o idioma atual (virgula em PT, ponto em EN). */
    public static String formatarValor(double valor, boolean agruparMilhares) {
        NumberFormat nf = NumberFormat.getNumberInstance(Idioma.atual());
        nf.setMinimumFractionDigits(2);
        nf.setMaximumFractionDigits(2);
        nf.setGroupingUsed(agruparMilhares);
        return nf.format(valor);
    }
}
