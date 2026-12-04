package principal;

import javax.swing.SwingUtilities;
import javax.swing.UIManager;

import util.Idioma;
import visao.TelaLogin;

/**
 * Classe principal do sistema: configura o idioma padrao e o visual (Look and Feel)
 * e abre a tela de login. Para executar, rode esta classe (Run As > Java Application).
 */
public class SistemaMedico {

    public static void main(String[] args) {
        configurarVisual();
        Idioma.definir(Idioma.PORTUGUES);
        SwingUtilities.invokeLater(() -> new TelaLogin().setVisible(true));
    }

    /** Usa o visual Nimbus quando disponivel (senao mantem o padrao do Java). */
    private static void configurarVisual() {
        try {
            for (UIManager.LookAndFeelInfo info : UIManager.getInstalledLookAndFeels()) {
                if ("Nimbus".equals(info.getName())) {
                    UIManager.setLookAndFeel(info.getClassName());
                    break;
                }
            }
        } catch (Exception e) {
            // se falhar, segue com o visual padrao
        }
    }
}
