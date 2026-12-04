package util;

import java.text.MessageFormat;
import java.util.Locale;
import java.util.ResourceBundle;

import javax.swing.UIManager;

/**
 * Internacionalizacao (i18n): guarda o idioma atual (portugues ou ingles) e
 * entrega os textos da interface a partir dos arquivos recursos/mensagens_*.properties.
 */
public final class Idioma {

    public static final Locale PORTUGUES = Locale.forLanguageTag("pt-BR");
    public static final Locale INGLES = Locale.forLanguageTag("en");

    private static final String BASE = "recursos.mensagens";
    private static Locale atual = PORTUGUES;
    private static ResourceBundle bundle = ResourceBundle.getBundle(BASE, atual);

    private Idioma() {
    }

    public static Locale atual() {
        return atual;
    }

    /** Troca o idioma da aplicacao (inclusive os botoes padrao dos JOptionPane). */
    public static void definir(Locale locale) {
        atual = locale;
        bundle = ResourceBundle.getBundle(BASE, locale);
        UIManager.put("OptionPane.yesButtonText", t("comum.sim"));
        UIManager.put("OptionPane.noButtonText", t("comum.nao"));
        UIManager.put("OptionPane.okButtonText", t("comum.ok"));
        UIManager.put("OptionPane.cancelButtonText", t("comum.cancelar"));
    }

    /** Devolve o texto da chave no idioma atual; aceita argumentos {0}, {1}... */
    public static String t(String chave, Object... args) {
        String texto = bundle.getString(chave);
        return args.length == 0 ? texto : MessageFormat.format(texto, args);
    }
}
