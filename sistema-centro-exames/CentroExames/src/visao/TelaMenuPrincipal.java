package visao;

import java.awt.Dimension;
import java.awt.Font;
import java.awt.GridLayout;
import java.util.function.Supplier;

import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JMenu;
import javax.swing.JMenuBar;
import javax.swing.JMenuItem;
import javax.swing.JPanel;
import javax.swing.SwingConstants;
import javax.swing.border.EmptyBorder;

import util.Idioma;

/**
 * Janela de menu principal: ponto de navegacao do sistema. Possui um botao para
 * cada funcionalidade (especialidades, medicos, listagem, usuarios e sair) e um
 * menu para trocar o idioma.
 */
public class TelaMenuPrincipal extends JFrame {

    private static final long serialVersionUID = 1L;

    private final String usuarioLogado;

    public TelaMenuPrincipal(String usuarioLogado) {
        this.usuarioLogado = usuarioLogado;
        setDefaultCloseOperation(EXIT_ON_CLOSE);
        setSize(460, 440);
        setLocationRelativeTo(null);
        montarTela();
    }

    /** (Re)monta menu e botoes; chamado de novo quando o idioma muda. */
    private void montarTela() {
        setTitle(Idioma.t("menu.titulo"));
        setJMenuBar(criarBarraIdioma());

        JPanel painel = new JPanel(new GridLayout(0, 1, 10, 10));
        painel.setBorder(new EmptyBorder(16, 40, 16, 40));

        JLabel boasVindas = new JLabel(Idioma.t("menu.bemvindo", usuarioLogado), SwingConstants.CENTER);
        boasVindas.setFont(boasVindas.getFont().deriveFont(Font.BOLD, 16f));
        painel.add(boasVindas);

        painel.add(criarBotaoAbrir("menu.especialidades", () -> new TelaGerenciarEspecialidades()));
        painel.add(criarBotaoAbrir("menu.medicos", () -> new TelaGerenciarMedicos()));
        painel.add(criarBotaoAbrir("menu.listagem", () -> new TelaListagemMedicos()));
        painel.add(criarBotaoAbrir("menu.usuarios", () -> new TelaGerenciarUsuarios(usuarioLogado)));

        JButton sair = criarBotaoMenu(Idioma.t("menu.sair"));
        sair.addActionListener(e -> System.exit(0));
        painel.add(sair);

        setContentPane(painel);
        revalidate();
    }

    /** Cria um botao padronizado do menu. */
    private JButton criarBotaoMenu(String texto) {
        JButton botao = new JButton(texto);
        botao.setFont(botao.getFont().deriveFont(Font.BOLD, 14f));
        botao.setPreferredSize(new Dimension(300, 42));
        return botao;
    }

    /** Cria um botao que abre a janela fornecida (criada somente no clique). */
    private JButton criarBotaoAbrir(String chave, Supplier<JFrame> janela) {
        JButton botao = criarBotaoMenu(Idioma.t(chave));
        botao.addActionListener(e -> janela.get().setVisible(true));
        return botao;
    }

    private JMenuBar criarBarraIdioma() {
        JMenu menuIdioma = new JMenu(Idioma.t("menu.idioma"));
        JMenuItem pt = new JMenuItem(Idioma.t("menu.idioma.pt"));
        JMenuItem en = new JMenuItem(Idioma.t("menu.idioma.en"));
        pt.addActionListener(e -> trocarIdioma(Idioma.PORTUGUES));
        en.addActionListener(e -> trocarIdioma(Idioma.INGLES));
        menuIdioma.add(pt);
        menuIdioma.add(en);
        JMenuBar barra = new JMenuBar();
        barra.add(menuIdioma);
        return barra;
    }

    private void trocarIdioma(java.util.Locale locale) {
        Idioma.definir(locale);
        montarTela();
    }
}
