package util;

import java.util.regex.Pattern;

import javax.swing.text.AttributeSet;
import javax.swing.text.BadLocationException;
import javax.swing.text.DocumentFilter;
import javax.swing.text.PlainDocument;
import javax.swing.JTextField;

/**
 * Validacoes dos campos da interface: formato de e-mail, CPF (com digitos
 * verificadores), CRM, valores monetarios e filtros que impedem a digitacao
 * de caracteres invalidos nos campos de texto.
 */
public final class ValidationUtils {

    /** Regras de digitacao (expressoes regulares aplicadas ao texto completo do campo). */
    public static Pattern regraDigitos(int max) {
        return Pattern.compile("\\d{0," + max + "}");
    }

    public static Pattern regraTexto(int max) {
        return Pattern.compile(".{0," + max + "}");
    }

    public static Pattern regraDecimal() {
        return Pattern.compile("\\d{0,6}([.,]\\d{0,2})?");
    }

    private static final Pattern EMAIL =
            Pattern.compile("^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$");

    private ValidationUtils() {
    }

    public static boolean vazio(String s) {
        return s == null || s.trim().isEmpty();
    }

    public static String somenteDigitos(String s) {
        return s == null ? "" : s.replaceAll("\\D", "");
    }

    public static boolean emailValido(String email) {
        return email != null && EMAIL.matcher(email.trim()).matches();
    }

    /** CRM: somente numeros, de 1 a 7 digitos, maior que zero. */
    public static boolean crmValido(String crm) {
        return crm != null && crm.matches("\\d{1,7}") && Integer.parseInt(crm) > 0;
    }

    /** Valida CPF pelos dois digitos verificadores (aceita com ou sem mascara). */
    public static boolean cpfValido(String texto) {
        String cpf = somenteDigitos(texto);
        if (cpf.length() != 11 || cpf.chars().distinct().count() == 1) {
            return false;
        }
        return digitoVerificador(cpf, 9) == cpf.charAt(9) - '0'
                && digitoVerificador(cpf, 10) == cpf.charAt(10) - '0';
    }

    private static int digitoVerificador(String cpf, int tamanho) {
        int soma = 0;
        for (int i = 0; i < tamanho; i++) {
            soma += (cpf.charAt(i) - '0') * (tamanho + 1 - i);
        }
        int resto = (soma * 10) % 11;
        return resto == 10 ? 0 : resto;
    }

    /** Converte texto (aceita virgula ou ponto) em valor; retorna null se invalido ou menor que zero. */
    public static Double lerValor(String texto) {
        if (vazio(texto)) {
            return null;
        }
        try {
            double v = Double.parseDouble(texto.trim().replace(',', '.'));
            return v >= 0 ? v : null;
        } catch (NumberFormatException e) {
            return null;
        }
    }

    /** Instala em um campo um filtro que so aceita texto que obedeca a regra informada. */
    public static FiltroDocumento aplicarFiltro(JTextField campo, Pattern regra) {
        FiltroDocumento filtro = new FiltroDocumento(regra);
        ((PlainDocument) campo.getDocument()).setDocumentFilter(filtro);
        return filtro;
    }

    /**
     * Filtro de documento: rejeita qualquer insercao/substituicao cujo resultado
     * nao obedeca a regra atual. A regra pode ser trocada em tempo de execucao.
     */
    public static class FiltroDocumento extends DocumentFilter {

        private Pattern regra;

        public FiltroDocumento(Pattern regra) {
            this.regra = regra;
        }

        public void setRegra(Pattern regra) {
            this.regra = regra;
        }

        @Override
        public void insertString(FilterBypass fb, int offset, String texto, AttributeSet attr)
                throws BadLocationException {
            replace(fb, offset, 0, texto, attr);
        }

        @Override
        public void replace(FilterBypass fb, int offset, int length, String texto, AttributeSet attr)
                throws BadLocationException {
            String atual = fb.getDocument().getText(0, fb.getDocument().getLength());
            String novo = atual.substring(0, offset) + (texto == null ? "" : texto)
                    + atual.substring(offset + length);
            if (regra.matcher(novo).matches()) {
                super.replace(fb, offset, length, texto, attr);
            }
        }
    }
}
