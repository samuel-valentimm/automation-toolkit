# Automation Toolkit

Ferramenta de automação desenvolvida em Python para criação, gerenciamento e verificação de backups.

O Automation Toolkit permite selecionar diretórios, compactar arquivos e subdiretórios em arquivos ZIP e gerenciar os backups por meio de uma interface de linha de comando (CLI).

O projeto também oferece configurações persistentes, limpeza baseada em períodos de retenção, registro de operações, auditoria de metadados e verificação de integridade dos backups.

## Funcionalidades

- [x] Criação de backups compactados em ZIP.
- [x] Inclusão recursiva de arquivos e subdiretórios.
- [x] Seleção de diretórios por caminho ou janela de seleção do Windows.
- [x] Validação do diretório de origem.
- [x] Configuração personalizada do período de retenção.
- [x] Limpeza de backups conforme o período configurado.
- [x] Preservação do backup mais recente durante a limpeza.
- [x] Preservação do único backup disponível.
- [x] Opção de limpeza automática ao iniciar o aplicativo.
- [x] Consulta de quantidade, tamanho e informações dos backups.
- [x] Registro de operações e erros em arquivos de log.
- [x] Criação e validação de metadados dos backups.
- [x] Auditoria de metadados.
- [x] Verificação da integridade dos arquivos ZIP.
- [x] Barra de progresso durante a verificação de integridade.
- [x] Recuperação de configurações inválidas ou corrompidas.
- [x] Testes automatizados com Pytest.

## Tecnologias

- Python 3.10 ou superior.
- Colorama 0.4.6.
- Pytest 9.2.0.

## Instalação

### 1. Pré-requisitos

Certifique-se de possuir o Python 3.10 ou superior instalado e disponível no PATH do Windows.

### 2. Clonar o repositório

```powershell
git clone https://github.com/samuel-valentimm/automation-toolkit.git
```

Entre na pasta do projeto:

```powershell
cd automation-toolkit
```

### 3. Criar o ambiente virtual

```powershell
python -m venv .venv
```

Ative o ambiente virtual no Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Instalar as dependências

```powershell
pip install -r requirements.txt
```

## Como utilizar

### Iniciar o programa

Na pasta principal do projeto, execute:

```powershell
python main.py
```

O programa apresentará um menu interativo com opções para criação de backups, limpeza, consulta de status, configurações e verificação de integridade.

### Criar backup

Selecione a opção correspondente no menu e informe o caminho do diretório desejado ou utilize a janela de seleção do Windows.

O programa percorre os arquivos e subdiretórios, compactando seu conteúdo em um arquivo ZIP.

Os arquivos originais não são alterados durante esse processo.

### Limpar backups antigos

A limpeza identifica os backups que ultrapassaram o período de retenção configurado.

Por segurança, o sistema preserva o backup mais recente e também evita remover o único backup disponível.

A operação pode ser executada manualmente ou automaticamente durante a inicialização, caso essa opção esteja habilitada nas configurações.

### Consultar status

A opção de status apresenta informações sobre os backups armazenados, incluindo:

- Quantidade de backups.
- Espaço total ocupado.
- Nome do backup mais recente.
- Data e horário de criação.
- Diretório de origem.
- Quantidade de arquivos incluídos.
- Situação dos metadados.

### Configurações

O sistema permite personalizar o período de retenção utilizando os valores disponíveis:

- 1 dia.
- 3 dias.
- 7 dias.
- 15 dias.
- 30 dias.
- 60 dias.

Também é possível ativar ou desativar a limpeza automática durante a inicialização.

As configurações são armazenadas em um arquivo JSON e possuem mecanismos de backup e recuperação em caso de valores inválidos ou corrupção.

### Verificação de integridade

O Automation Toolkit permite verificar a integridade dos arquivos ZIP utilizando a validação de CRC dos arquivos compactados.

Durante o processo, uma barra de progresso apresenta o andamento da verificação.

## Armazenamento de dados

Os dados gerados pelo programa são armazenados separadamente do código-fonte, no diretório:

```text
Documents/
└── Automation Toolkit/
    ├── backups/
    ├── config_backups/
    ├── logs/
    ├── metadata/
    └── config.json
```

Essa organização mantém os dados do usuário independentes da localização do programa.

### Principais diretórios e arquivos

- **backups/:** armazena os arquivos ZIP gerados.
- **config_backups/:** mantém cópias anteriores das configurações.
- **logs/:** armazena os registros de execução.
- **metadata/:** contém os metadados associados aos backups.
- **config.json:** armazena as configurações atuais.

## Logs

O sistema utiliza logging para registrar operações, avisos e erros.

O arquivo principal de registro é:

```text
Documents\Automation Toolkit\logs\automation.log
```

As mensagens são apresentadas no terminal com identificação visual por cores e armazenadas no arquivo de log sem formatação de cores.

## Testes automatizados

O projeto utiliza Pytest para verificar o comportamento dos módulos e suas funcionalidades.

Para executar a suíte completa, utilize na pasta principal do projeto:

```powershell
pytest -v
```

Os testes abrangem criação e limpeza de backups, configurações, metadados, integridade, logging e comportamento da interface de linha de comando.

## Estrutura do projeto

```text
automation-toolkit/
│
├── src/
│   ├── backup.py
│   ├── cleanup.py
│   ├── cli.py
│   ├── config.py
│   ├── integrity.py
│   ├── logger.py
│   ├── metadata.py
│   ├── paths.py
│   └── progress.py
│
├── tests/
│   └── ...
│
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

### Principais módulos

- **backup.py:** criação e compactação dos backups.
- **cleanup.py:** identificação e remoção de backups antigos.
- **cli.py:** menus e interação com o usuário.
- **config.py:** gerenciamento, validação e recuperação das configurações.
- **integrity.py:** verificação da integridade dos arquivos ZIP.
- **logger.py:** configuração do registro de operações e erros.
- **metadata.py:** criação, leitura e validação dos metadados.
- **paths.py:** definição dos diretórios utilizados pelo programa.
- **progress.py:** barra de progresso e controle da exibição de logs durante operações.
- **main.py:** ponto de entrada da aplicação.

## Segurança e observações

- A limpeza atua exclusivamente sobre os arquivos ZIP armazenados no diretório de backups do Automation Toolkit.
- Os arquivos originais não são removidos durante a criação dos backups.
- O backup mais recente é preservado durante a limpeza.
- O único backup disponível também é preservado.
- Configurações inválidas ou corrompidas impedem a execução da limpeza até que sejam recuperadas.
- Recomenda-se manter cópias dos backups em outro dispositivo ou local de armazenamento.

## Melhorias futuras

Funcionalidades consideradas para versões posteriores:

- Interface gráfica para gerenciamento dos backups.
- Refatoração e expansão da arquitetura modular.
- Gerenciamento de armazenamento.
- Novas opções de limpeza segura.
- Suporte a outros formatos de compactação.
- Melhorias na experiência de utilização.

## Status do projeto

**Versão 2.0 — Em fase de finalização.**

O Automation Toolkit é um projeto de portfólio desenvolvido para aprofundar conhecimentos em Python, automação de arquivos, organização de módulos, tratamento de exceções, logging, testes automatizados e controle de versão com Git.