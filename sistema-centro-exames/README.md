# Sistema de Gestão de Centro de Exames Médicos

Sistema desktop em **Java Swing** para gerenciar médicos, especialidades e usuários de um centro de exames. Projeto acadêmico em camadas, com persistência em **MySQL via JDBC**, validações de dados e interface em português e inglês.

## Funcionalidades

- **Login** com usuários ativos/inativos e senhas armazenadas como hash SHA-256 no banco (nunca em texto puro).
- **CRUD de médicos**: nome, e-mail, CRM, CPF, valor da consulta e especialidade.
- **CRUD de especialidades** e **CRUD de usuários**.
- **Listagem de médicos** com ordenação por nome, CRM, especialidade ou valor, em ambos os sentidos.
- **Internacionalização** pt-BR / inglês via arquivos `.properties` e `ResourceBundle`.
- **Validações**: CPF com cálculo dos dígitos verificadores, CRM, e-mail, valores monetários e filtros que impedem caracteres inválidos durante a digitação.
- **Visual Nimbus** com fallback para o visual padrão do Java.

## Arquitetura em camadas

```
src/
  principal/    SistemaMedico (ponto de entrada)
  visao/        Telas Swing (login, menu, cadastros e listagem)
  modelo/       Usuario, Especialidade, Medico
  persistencia/ DatabaseConnector + Repositorio* (JDBC)
  util/         ValidationUtils, Idioma, Ui
  recursos/     mensagens.properties / mensagens_pt_BR / mensagens_en
BANCO_DADOS/centro_exames.sql   criação do banco, usuário e dados de teste
CentroExames/                   projeto Eclipse (.classpath, .project, lib)
```

## Como executar

### 1. Banco de dados

Execute `BANCO_DADOS/centro_exames.sql` no MySQL (HeidiSQL, Workbench ou `mysql -u root -p < centro_exames.sql`). O script cria o banco `centro_exames`, o usuário `centro_user` e dados de teste.

```powershell
mysql -u root -p < BANCO_DADOS\centro_exames.sql
```

Login de teste: `admin` / `admin123` (também `maria` / `maria123`; o usuário `inativo` não entra).

> As credenciais padrão são apenas para desenvolvimento local. `DatabaseConnector` lê `DB_URL`, `DB_USER` e `DB_PASS` do ambiente, permitindo usar outro banco sem alterar o código.

### 2. Java

Requer **JDK 8+**. O driver JDBC (mysql-connector-j.jar) já está em `CentroExames/lib` e referenciado no `.classpath`.

```powershell
cd sistema-centro-exames
javac -cp "CentroExames\lib\mysql-connector-j.jar" -d out (Get-ChildItem CentroExames\src -Recurse -Filter *.java).FullName
java -cp "out;CentroExames\lib\mysql-connector-j.jar;CentroExames\src" principal.SistemaMedico
```

No Eclipse: `File > Import > General > Existing Projects into Workspace > CentroExames`, depois execute `src/principal/SistemaMedico.java` com **Run As > Java Application**.

## Observações

Os dados do script SQL são fictícios e destinam-se apenas a testes locais. As credenciais de exemplo não devem ser usadas em produção.
