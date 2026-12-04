package persistencia;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

import modelo.Especialidade;
import modelo.Medico;

/**
 * Camada de persistencia (JDBC) dos medicos: CRUD, pesquisa por nome/CPF/CRM,
 * listagem ordenada e verificacoes de duplicidade de CPF e CRM.
 */
public class RepositorioMedico {

    public static final String BUSCA_NOME = "NOME";
    public static final String BUSCA_CPF = "CPF";
    public static final String BUSCA_CRM = "CRM";

    private static final String SELECT_BASE =
            "SELECT m.id, m.nome, m.email, m.valor_consulta, m.crm, m.cpf, "
            + "e.IdEspecialidade, e.NomeEspecialidade, e.descricao "
            + "FROM medico m INNER JOIN especialidade e ON e.IdEspecialidade = m.especialidade_id ";

    public void salvar(Medico m) throws SQLException {
        String sql = "INSERT INTO medico (nome, email, valor_consulta, crm, cpf, especialidade_id) "
                + "VALUES (?, ?, ?, ?, ?, ?)";
        try (Connection c = DatabaseConnector.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            preencher(ps, m);
            ps.executeUpdate();
        }
    }

    public void alterar(Medico m) throws SQLException {
        String sql = "UPDATE medico SET nome = ?, email = ?, valor_consulta = ?, crm = ?, cpf = ?, "
                + "especialidade_id = ? WHERE id = ?";
        try (Connection c = DatabaseConnector.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            preencher(ps, m);
            ps.setInt(7, m.getId());
            ps.executeUpdate();
        }
    }

    public void excluir(int id) throws SQLException {
        try (Connection c = DatabaseConnector.getConnection();
             PreparedStatement ps = c.prepareStatement("DELETE FROM medico WHERE id = ?")) {
            ps.setInt(1, id);
            ps.executeUpdate();
        }
    }

    /**
     * Pesquisa complexa: o tipo (NOME, CPF ou CRM) define a coluna usada no filtro
     * e o termo pode ser parcial ou vazio (lista todos).
     */
    public List<Medico> pesquisar(String tipo, String termo) throws SQLException {
        String coluna;
        if (BUSCA_CPF.equals(tipo)) {
            coluna = "m.cpf";
        } else if (BUSCA_CRM.equals(tipo)) {
            coluna = "CAST(m.crm AS CHAR)";
        } else {
            coluna = "m.nome";
        }
        String sql = SELECT_BASE + "WHERE " + coluna + " LIKE ? ORDER BY m.nome";
        try (Connection c = DatabaseConnector.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setString(1, "%" + termo + "%");
            try (ResultSet rs = ps.executeQuery()) {
                return lerLista(rs);
            }
        }
    }

    /**
     * Listagem ordenada. O campo e escolhido de uma lista fixa (nunca concatenado
     * direto da tela), evitando SQL injection.
     */
    public List<Medico> listarOrdenado(String campo, boolean crescente) throws SQLException {
        String coluna;
        switch (campo) {
            case "crm":           coluna = "m.crm"; break;
            case "especialidade": coluna = "e.NomeEspecialidade"; break;
            case "valor":         coluna = "m.valor_consulta"; break;
            default:              coluna = "m.nome";
        }
        String sql = SELECT_BASE + "ORDER BY " + coluna + (crescente ? " ASC" : " DESC") + ", m.nome";
        try (Connection c = DatabaseConnector.getConnection();
             PreparedStatement ps = c.prepareStatement(sql);
             ResultSet rs = ps.executeQuery()) {
            return lerLista(rs);
        }
    }

    public boolean existeCpf(String cpf, int idIgnorar) throws SQLException {
        return existe("SELECT 1 FROM medico WHERE cpf = ? AND id <> ?", cpf, idIgnorar);
    }

    public boolean existeCrm(int crm, int idIgnorar) throws SQLException {
        return existe("SELECT 1 FROM medico WHERE crm = ? AND id <> ?", crm, idIgnorar);
    }

    // ---------- metodos auxiliares ----------

    private boolean existe(String sql, Object valor, int idIgnorar) throws SQLException {
        try (Connection c = DatabaseConnector.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setObject(1, valor);
            ps.setInt(2, idIgnorar);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next();
            }
        }
    }

    private void preencher(PreparedStatement ps, Medico m) throws SQLException {
        ps.setString(1, m.getNome());
        ps.setString(2, m.getEmail());
        ps.setDouble(3, m.getValorConsulta());
        ps.setInt(4, m.getCrm());
        ps.setString(5, m.getCpf());
        ps.setInt(6, m.getEspecialidade().getId());
    }

    private List<Medico> lerLista(ResultSet rs) throws SQLException {
        List<Medico> lista = new ArrayList<>();
        while (rs.next()) {
            Medico m = new Medico();
            m.setId(rs.getInt("id"));
            m.setNome(rs.getString("nome"));
            m.setEmail(rs.getString("email"));
            m.setValorConsulta(rs.getDouble("valor_consulta"));
            m.setCrm(rs.getInt("crm"));
            m.setCpf(rs.getString("cpf"));
            m.setEspecialidade(new Especialidade(rs.getInt("IdEspecialidade"),
                    rs.getString("NomeEspecialidade"), rs.getString("descricao")));
            lista.add(m);
        }
        return lista;
    }
}
