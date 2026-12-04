package persistencia;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

import modelo.Usuario;

/**
 * Camada de persistencia (JDBC) dos usuarios: login e CRUD.
 * A senha nunca e guardada em texto puro; o MySQL grava o hash SHA2-256.
 */
public class RepositorioUsuario {

    /** Retorna true se existir usuario ativo com o username e a senha informados. */
    public boolean validarLogin(String username, String senha) throws SQLException {
        String sql = "SELECT 1 FROM usuario WHERE username = ? AND senha_hash = SHA2(?, 256) AND ativo = 1";
        try (Connection c = DatabaseConnector.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setString(1, username);
            ps.setString(2, senha);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next();
            }
        }
    }

    public void salvar(Usuario u) throws SQLException {
        String sql = "INSERT INTO usuario (nome, username, senha_hash, ativo) VALUES (?, ?, SHA2(?, 256), ?)";
        try (Connection c = DatabaseConnector.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setString(1, u.getNome());
            ps.setString(2, u.getUsername());
            ps.setString(3, u.getSenha());
            ps.setBoolean(4, u.isAtivo());
            ps.executeUpdate();
        }
    }

    /** Altera o usuario; a senha so e trocada se uma nova senha foi informada. */
    public void alterar(Usuario u) throws SQLException {
        boolean trocaSenha = u.getSenha() != null && !u.getSenha().isEmpty();
        String sql = trocaSenha
                ? "UPDATE usuario SET nome = ?, username = ?, ativo = ?, senha_hash = SHA2(?, 256) WHERE IdUsuario = ?"
                : "UPDATE usuario SET nome = ?, username = ?, ativo = ? WHERE IdUsuario = ?";
        try (Connection c = DatabaseConnector.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setString(1, u.getNome());
            ps.setString(2, u.getUsername());
            ps.setBoolean(3, u.isAtivo());
            if (trocaSenha) {
                ps.setString(4, u.getSenha());
                ps.setInt(5, u.getId());
            } else {
                ps.setInt(4, u.getId());
            }
            ps.executeUpdate();
        }
    }

    public void excluir(int id) throws SQLException {
        try (Connection c = DatabaseConnector.getConnection();
             PreparedStatement ps = c.prepareStatement("DELETE FROM usuario WHERE IdUsuario = ?")) {
            ps.setInt(1, id);
            ps.executeUpdate();
        }
    }

    /** Pesquisa por parte do nome ou do username (texto vazio lista todos). */
    public List<Usuario> pesquisar(String termo) throws SQLException {
        String sql = "SELECT IdUsuario, nome, username, ativo FROM usuario "
                + "WHERE nome LIKE ? OR username LIKE ? ORDER BY nome";
        List<Usuario> lista = new ArrayList<>();
        try (Connection c = DatabaseConnector.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setString(1, "%" + termo + "%");
            ps.setString(2, "%" + termo + "%");
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) {
                    lista.add(new Usuario(rs.getInt("IdUsuario"), rs.getString("nome"),
                            rs.getString("username"), rs.getBoolean("ativo")));
                }
            }
        }
        return lista;
    }

    /** Verifica duplicidade de username (idIgnorar = id do proprio registro na edicao, 0 na inclusao). */
    public boolean existeUsername(String username, int idIgnorar) throws SQLException {
        String sql = "SELECT 1 FROM usuario WHERE username = ? AND IdUsuario <> ?";
        try (Connection c = DatabaseConnector.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setString(1, username);
            ps.setInt(2, idIgnorar);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next();
            }
        }
    }
}
