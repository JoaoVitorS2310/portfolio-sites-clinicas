package visao;

import java.awt.Font;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;
import java.sql.SQLException;
import java.util.Locale;

import javax.swing.JButton;
import javax.swing.JComboBox;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JPasswordField;
import javax.swing.JTextField;
import javax.swing.SwingConstants;
import javax.swing.border.EmptyBorder;

import persistencia.RepositorioUsuario;
import util.Idioma;
import util.Ui;
import util.ValidationUtils;

/**
 * Janela de login: valida usuario e senha no banco e abre o menu principal.
 * Permite alternar o idioma (Portugues/Ingles) antes de entrar.
 */
public class TelaLogin extends JFrame {

    private static final long serialVersionUID = 1L;

    private JTextField txtUser;
    private JPasswordField txtPass;
    private JComboBox<String> comboIdioma;
    private Locale currentLocale = Idioma.atual();

    private JLabel lblTitulo;
    private JLabel lblUser;
    private JLabel lblPass;
    private JLabel lblIdioma;
    private JButton btnEntrar;
    private JButton btnSair;

    private final RepositorioUsuario repositorio = new RepositorioUsuario();

    public TelaLogin() {
        montarTela();
        updateTexts(currentLocale);
    }

    /** Cria os componentes e organiza o layout da janela. */
    private void montarTela() {
        setDefaultCloseOperation(EXIT_ON_CLOSE);
        setSize(420, 340);
        setLocationRelativeTo(null);
        setResizable(false);

        JPanel painel = new JPanel(new GridBagLayout());
        painel.setBorder(new EmptyBorder(16, 24, 16, 24));
        setContentPane(painel);

        lblTitulo = new JLabel("", SwingConstants.CENTER);
        lblTitulo.setFont(lblTitulo.getFont().deriveFont(Font.BOLD, 20f));
        lblUser = new JLabel();
        lblPass = new JLabel();
        lblIdioma = new JLabel();

        txtUser = new JTextField(18);
        txtPass = new JPasswordField(18);
        estilizarCampo(txtUser);
        estilizarCampo(txtPass);
        ValidationUtils.aplicarFiltro(txtUser, ValidationUtils.regraTexto(30));

        comboIdioma = new JComboBox<>(new String[] { "Português", "English" });
        comboIdioma.setSelectedIndex(currentLocale.getLanguage().equals("en") ? 1 : 0);
        comboIdioma.addActionListener(e -> trocarIdioma());

        btnEntrar = new JButton();
        btnEntrar.addActionListener(e -> autenticar());
        btnSair = new JButton();
        btnSair.addActionListener(e -> System.exit(0));
        getRootPane().setDefaultButton(btnEntrar);

        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(6, 4, 6, 4);
        g.fill = GridBagConstraints.HORIZONTAL;
        g.gridx = 0; g.gridy = 0; g.gridwidth = 2;
        painel.add(lblTitulo, g);

        g.gridwidth = 1; g.gridy = 1;
        painel.add(lblUser, g);
        g.gridx = 1; g.weightx = 1;
        painel.add(txtUser, g);

        g.gridx = 0; g.gridy = 2; g.weightx = 0;
        painel.add(lblPass, g);
        g.gridx = 1; g.weightx = 1;
        painel.add(txtPass, g);

        g.gridx = 0; g.gridy = 3; g.weightx = 0;
        painel.add(lblIdioma, g);
        g.gridx = 1; g.weightx = 1;
        painel.add(comboIdioma, g);

        JPanel botoes = new JPanel();
        botoes.add(btnEntrar);
        botoes.add(btnSair);
        g.gridx = 0; g.gridy = 4; g.gridwidth = 2;
        painel.add(botoes, g);
    }

    /** Aplica fonte maior ao campo de texto. */
    private void estilizarCampo(JTextField campo) {
        campo.setFont(campo.getFont().deriveFont(15f));
    }

    /** Atualiza todos os textos da tela para o idioma informado. */
    private void updateTexts(Locale locale) {
        currentLocale = locale;
        setTitle(Idioma.t("login.titulo"));
        lblTitulo.setText(Idioma.t("app.titulo"));
        lblUser.setText(Idioma.t("login.usuario"));
        lblPass.setText(Idioma.t("login.senha"));
        lblIdioma.setText(Idioma.t("login.idioma"));
        btnEntrar.setText(Idioma.t("login.entrar"));
        btnSair.setText(Idioma.t("login.sair"));
    }

    private void trocarIdioma() {
        Locale escolhido = comboIdioma.getSelectedIndex() == 1 ? Idioma.INGLES : Idioma.PORTUGUES;
        Idioma.definir(escolhido);
        updateTexts(escolhido);
    }

    /** Valida os campos, consulta o banco e abre o menu se o login estiver correto. */
    private void autenticar() {
        String usuario = txtUser.getText().trim();
        String senha = new String(txtPass.getPassword());
        if (ValidationUtils.vazio(usuario) || senha.isEmpty()) {
            Ui.erro(this, Idioma.t("login.erro.vazio"));
            return;
        }
        try {
            if (repositorio.validarLogin(usuario, senha)) {
                dispose();
                new TelaMenuPrincipal(usuario).setVisible(true);
            } else {
                Ui.erro(this, Idioma.t("login.erro.invalido"));
                txtPass.setText("");
            }
        } catch (SQLException ex) {
            Ui.erroBanco(this, ex);
        }
    }
}
