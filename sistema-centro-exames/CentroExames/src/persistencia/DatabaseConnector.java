package persistencia;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;

/**
 * Centraliza os dados de conexao e fornece conexoes JDBC com o MySQL.
 * Para mudar servidor, usuario ou senha basta alterar as constantes abaixo.
 */
public final class DatabaseConnector {

    private static final String URL = System.getenv().getOrDefault("DB_URL",
            "jdbc:mysql://localhost:3306/centro_exames"
            + "?useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=UTC&characterEncoding=UTF-8");
    private static final String USER = System.getenv().getOrDefault("DB_USER", "centro_user");
    private static final String PASS = System.getenv().getOrDefault("DB_PASS", "centro123");

    private DatabaseConnector() {
    }

    /** Abre uma nova conexao JDBC (quem chamar deve fechar, de preferencia com try-with-resources). */
    public static Connection getConnection() throws SQLException {
        return DriverManager.getConnection(URL, USER, PASS);
    }
}
