package persistencia;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

import modelo.Especialidade;

/**
 * Camada de persistencia (JDBC) das especialidades: CRUD, pesquisa e
 * verificacoes de duplicidade e de uso (integridade referencial).
 */
public class RepositorioEspecialidade {

    public void salvar(Especialidade e) throws SQLException {
        String sql = "INSERT INTO especialidade (NomeEspecialidade, descricao) VALUES (?, ?)";
        try (Connection c = DatabaseConnector.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setString(1, e.getNome());
            ps.setString(2, e.getDescricao());
            ps.executeUpdate();
        }
    }

    public void alterar(Especialidade e) throws SQLException {
        String sql = "UPDATE especialidade SET NomeEspecialidade = ?, descricao = ? WHERE IdEspecialidade = ?";
        try (Connection c = DatabaseConnector.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setString(1, e.getNome());
            ps.setString(2, e.getDescricao());
            ps.setInt(3, e.getId());
            ps.executeUpdate();
        }
    }

    public void excluir(int id) throws SQLException {
        try (Connection c = DatabaseConnector.getConnection();
             PreparedStatement ps = c.prepareStatement("DELETE FROM especialidade WHERE IdEspecialidade = ?")) {
            ps.setInt(1, id);
            ps.executeUpdate();
        }
    }

    /** Lista todas as especialidades em ordem alfabetica. */
    public List<Especialidade> listar() throws SQLException {
        return pesquisar("");
    }

    /** Pesquisa por parte do nome (texto vazio lista todas). */
    public List<Especialidade> pesquisar(String termo) throws SQLException {
        String sql = "SELECT IdEspecialidade, NomeEspecialidade, descricao FROM especialidade "
                + "WHERE NomeEspecialidade LIKE ? ORDER BY NomeEspecialidade";
        List<Especialidade> lista = new ArrayList<>();
        try (Connection c = DatabaseConnector.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setString(1, "%" + termo + "%");
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) {
                    lista.add(new Especialidade(rs.getInt(1), rs.getString(2), rs.getString(3)));
                }
            }
        }
        return lista;
    }

    /** Verifica duplicidade de nome (idIgnorar = id do proprio registro na edicao, 0 na inclusao). */
    public boolean existeNome(String nome, int idIgnorar) throws SQLException {
        String sql = "SELECT 1 FROM especialidade WHERE NomeEspecialidade = ? AND IdEspecialidade <> ?";
        try (Connection c = DatabaseConnector.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setString(1, nome);
            ps.setInt(2, idIgnorar);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next();
            }
        }
    }

    /** Conta quantos medicos usam a especialidade (impede exclusao quando maior que zero). */
    public int contarMedicos(int idEspecialidade) throws SQLException {
        String sql = "SELECT COUNT(*) FROM medico WHERE especialidade_id = ?";
        try (Connection c = DatabaseConnector.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setInt(1, idEspecialidade);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next() ? rs.getInt(1) : 0;
            }
        }
    }
}
