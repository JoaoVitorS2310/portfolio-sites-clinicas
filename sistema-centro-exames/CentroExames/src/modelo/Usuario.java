package modelo;

/**
 * Classe de modelo que representa um usuario do sistema (login).
 * Transporta os dados entre a interface grafica e o banco de dados.
 */
public class Usuario {

    private int id;
    private String nome;
    private String username;
    private String senha; // texto puro, usado apenas para gravar (o banco guarda o hash SHA2)
    private boolean ativo = true;

    public Usuario() {
    }

    public Usuario(int id, String nome, String username, boolean ativo) {
        this.id = id;
        this.nome = nome;
        this.username = username;
        this.ativo = ativo;
    }

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }

    public String getNome() { return nome; }
    public void setNome(String nome) { this.nome = nome; }

    public String getUsername() { return username; }
    public void setUsername(String username) { this.username = username; }

    public String getSenha() { return senha; }
    public void setSenha(String senha) { this.senha = senha; }

    public boolean isAtivo() { return ativo; }
    public void setAtivo(boolean ativo) { this.ativo = ativo; }
}
