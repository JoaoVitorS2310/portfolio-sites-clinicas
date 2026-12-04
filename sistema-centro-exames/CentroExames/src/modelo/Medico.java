package modelo;

/**
 * Classe de modelo que representa um medico (cadastro intermediario).
 * Cada medico esta associado a uma Especialidade (relacionamento N:1).
 */
public class Medico {

    private int id;
    private String nome;
    private String email;
    private double valorConsulta;
    private int crm;
    private String cpf; // somente digitos (11)
    private Especialidade especialidade;

    public Medico() {
    }

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }

    public String getNome() { return nome; }
    public void setNome(String nome) { this.nome = nome; }

    public String getEmail() { return email; }
    public void setEmail(String email) { this.email = email; }

    public double getValorConsulta() { return valorConsulta; }
    public void setValorConsulta(double valorConsulta) { this.valorConsulta = valorConsulta; }

    public int getCrm() { return crm; }
    public void setCrm(int crm) { this.crm = crm; }

    public String getCpf() { return cpf; }
    public void setCpf(String cpf) { this.cpf = cpf; }

    public Especialidade getEspecialidade() { return especialidade; }
    public void setEspecialidade(Especialidade especialidade) { this.especialidade = especialidade; }

    /** Devolve o CPF no formato 000.000.000-00 para exibicao. */
    public String getCpfFormatado() {
        if (cpf == null || cpf.length() != 11) {
            return cpf;
        }
        return cpf.substring(0, 3) + "." + cpf.substring(3, 6) + "."
                + cpf.substring(6, 9) + "-" + cpf.substring(9);
    }

    @Override
    public String toString() {
        return nome;
    }
}
