# Automation Toolkit

Ferramenta de automação desenvolvida em Python para criação, gerenciamento e verificação de backups.

O Automation Toolkit permite selecionar diretórios, compactar arquivos e subdiretórios em arquivos ZIP e gerenciar os backups por meio de um menu interativo.

A aplicação oferece configurações personalizáveis, limpeza baseada em períodos de retenção, registro de operações, auditoria de metadados e verificação de integridade dos backups.

## Download e utilização

### 1. Baixar o programa

Para utilizar o Automation Toolkit, não é necessário instalar Python ou baixar o código-fonte.

Acesse a página de versões do projeto:

**[Baixar Automation Toolkit — GitHub Releases](https://github.com/samuel-valentimm/automation-toolkit/releases/latest)**

Na seção de arquivos da versão desejada, baixe:

`AutomationToolkit.exe`

O arquivo será baixado normalmente para a pasta **Downloads** do Windows.

### 2. Executar o programa

Após o download:

1. Abra a pasta Downloads.
2. Localize o arquivo `AutomationToolkit.exe`.
3. Dê dois cliques para iniciar o programa.

O Automation Toolkit será aberto em uma janela de terminal, apresentando um menu com opções numeradas.

**Importante:** a janela de terminal faz parte do funcionamento normal do programa. Ela é a interface utilizada para apresentar as opções e receber os comandos do usuário. Não é um erro ou uma falha na inicialização.

Basta digitar o número da operação desejada e pressionar Enter.

### 3. Criar um atalho na Área de Trabalho

Para facilitar o acesso ao programa, você pode criar um atalho:

1. Abra a pasta onde está o arquivo `AutomationToolkit.exe`.
2. Clique com o botão direito sobre ele.
3. Selecione **Mostrar mais opções**, caso necessário.
4. Escolha **Enviar para → Área de trabalho (criar atalho)**.

Depois disso, você poderá iniciar o Automation Toolkit diretamente pela Área de Trabalho, sem precisar abrir a pasta Downloads novamente.

### 4. Conhecendo o menu principal

Ao iniciar, o programa apresenta as seguintes opções:

| Opção | Funcionalidade |
|---|---|
| 1 | Criar backup |
| 2 | Limpar backups antigos |
| 3 | Consultar status |
| 4 | Configurações |
| 5 | Verificar integridade dos backups |
| 6 | Sair |

As operações são realizadas pelo próprio menu. Não é necessário utilizar comandos do Windows ou conhecer programação.

### 5. Criar um backup

Selecione a opção **1 - Criar backup**.

Você poderá informar o caminho da pasta que deseja copiar ou utilizar a janela de seleção de diretórios do Windows.

**Exemplo de caminho:**

Imagine que você tenha uma pasta chamada `diretorio-exemplo` na Área de Trabalho do Windows.

O caminho poderia ser:

```text
C:\Users\SeuUsuario\Desktop\diretorio-exemplo
```

Substitua `SeuUsuario` pelo nome da sua conta do Windows e adapte o caminho conforme a localização da pasta.

Ao informar esse caminho, o Automation Toolkit utilizará o conteúdo da pasta selecionada para criar o arquivo ZIP do backup.

O programa percorre os arquivos e subdiretórios selecionados e compacta seu conteúdo em um arquivo ZIP.

Os arquivos originais permanecem no local de origem. A criação do backup não os remove nem altera.

**Acompanhamento do backup:**

Durante a criação, o programa exibe uma barra de progresso que informa a porcentagem concluída e o volume de dados processados.

Os arquivos são processados em blocos de 1 MB, permitindo acompanhar o andamento da operação também durante backups de arquivos grandes.

### 6. Consultar os backups

A opção **3 - Consultar status** apresenta informações sobre os backups armazenados, incluindo:

- Quantidade de backups.
- Espaço total ocupado.
- Nome do backup mais recente.
- Data e horário de criação.
- Diretório de origem.
- Quantidade de arquivos incluídos.
- Situação dos metadados.

### 7. Configurar o programa

Na opção **4 - Configurações**, é possível personalizar o funcionamento do Automation Toolkit.

O período de retenção pode ser definido entre os seguintes valores:

- 1 dia.
- 3 dias.
- 7 dias.
- 15 dias.
- 30 dias.
- 60 dias.

Também é possível ativar ou desativar a limpeza automática durante a inicialização.

As configurações são salvas automaticamente e permanecem disponíveis nas próximas execuções.

### 8. Limpar backups antigos

A opção **2 - Limpar backups antigos** executa a limpeza manual dos arquivos ZIP que ultrapassaram o período de retenção configurado.

O sistema possui mecanismos de segurança para preservar o backup mais recente e evitar a remoção do único backup disponível.

A limpeza automática também pode ser executada durante a inicialização, caso esteja habilitada nas configurações.

### 9. Verificar a integridade

A opção **5 - Verificar integridade dos backups** permite verificar se os arquivos ZIP armazenados estão íntegros.

O programa utiliza validação CRC dos arquivos compactados e apresenta uma barra de progresso durante a operação.

Ao final, é exibido um resumo dos backups verificados, íntegros, corrompidos ou não verificáveis.

## Onde ficam os backups e as configurações?

O Automation Toolkit cria automaticamente uma pasta de dados no diretório Documentos do Windows.

O caminho completo normalmente será:

```text
C:\Users\<usuario>\Documents\Automation Toolkit
```

Substitua `<usuario>` pelo nome da sua conta do Windows.

A estrutura da pasta é organizada da seguinte maneira:

```text
Documents/
└── Automation Toolkit/
    ├── backups/
    ├── config_backups/
    ├── logs/
    ├── metadata/
    └── config.json
```

Essa pasta é independente da localização do executável.

Isso significa que você pode manter o programa na Área de Trabalho, em Downloads ou em outra pasta, sem precisar armazenar os backups junto dele.

### O que cada pasta armazena?

- **backups/:** arquivos ZIP gerados pelo programa.
- **config_backups/:** cópias anteriores das configurações.
- **logs/:** registros das operações e erros.
- **metadata/:** informações associadas aos backups.
- **config.json:** configurações atuais do programa.

**Atenção:** não exclua essa pasta se desejar preservar seus backups, configurações e registros.

### Arquivo de registro

O programa mantém um histórico de operações, avisos e erros no arquivo:

```text
C:\Users\<usuario>\Documents\Automation Toolkit\logs\automation.log
```

Esses registros podem ajudar a identificar problemas durante a utilização e acompanhar as operações realizadas.

As mensagens exibidas no terminal podem utilizar cores para facilitar a identificação dos diferentes tipos de registro. O arquivo de log mantém os registros sem formatação de cores.

## Avisos importantes

- O Automation Toolkit utiliza uma janela de terminal como interface principal. Ela é necessária para o funcionamento do programa.
- Não é necessário instalar Python para utilizar o arquivo `.exe`.
- Durante a criação, limpeza ou verificação de backups, aguarde a conclusão da operação antes de fechar o programa.
- A limpeza automática pode ser ativada ou desativada nas configurações.
- A limpeza remove os arquivos ZIP que ultrapassaram o período de retenção e seus respectivos arquivos de metadados, sem atuar sobre os arquivos originais da pasta de origem.
- A criação de backups não remove os arquivos originais.
- Recomenda-se manter cópias dos backups em outro dispositivo ou local de armazenamento.

### Sobre os avisos de segurança do Windows

Ao executar um programa baixado da internet, o Windows pode apresentar um aviso do Microsoft Defender SmartScreen informando que não reconhece o aplicativo ou seu editor.

Isso pode acontecer com executáveis independentes que ainda não possuem reputação ou assinatura digital reconhecida pelo Windows.

Se esse aviso aparecer, verifique se o arquivo foi baixado da página oficial de Releases deste repositório. Só prossiga se confiar na origem do arquivo.

## Para desenvolvedores

O Automation Toolkit também está disponível como projeto Python, permitindo estudar seu funcionamento, executar testes e modificar seu código-fonte.

### Tecnologias utilizadas

- Python 3.10 ou superior.
- Colorama 0.4.6.
- Pytest 9.2.0.
- PyInstaller 6.22.3 (empacotamento do executável).

### Instalação do ambiente de desenvolvimento

#### 1. Pré-requisitos

Instale o Python 3.10 ou superior e certifique-se de que ele esteja disponível no PATH do Windows.

#### 2. Clonar o repositório

```powershell
git clone https://github.com/samuel-valentimm/automation-toolkit.git
```

Entre na pasta do projeto:

```powershell
cd automation-toolkit
```

#### 3. Criar o ambiente virtual

```powershell
python -m venv .venv
```

Ative o ambiente virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

#### 4. Instalar as dependências

```powershell
pip install -r requirements.txt
```

### Executar pelo Python

Na pasta principal do projeto, execute:

```powershell
python main.py
```

O programa apresentará o mesmo menu interativo disponível no executável.

### Executar os testes automatizados

O projeto utiliza Pytest para verificar o comportamento dos módulos e suas funcionalidades.

Para executar a suíte completa:

```powershell
pytest -v
```

Os testes abrangem criação e limpeza de backups, configurações, metadados, integridade, logging e comportamento da interface de linha de comando.

### Gerar o executável

Para instalar as dependências de compilação:

```powershell
pip install -r requirements-build.txt
```

Para gerar o executável:

```powershell
pyinstaller --clean --noconfirm --onefile --console --name AutomationToolkit --paths src main.py
```

O arquivo gerado estará disponível em:

```text
dist/AutomationToolkit.exe
```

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
├── requirements-build.txt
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

## Segurança e confiabilidade

O projeto implementa mecanismos para reduzir riscos durante o gerenciamento dos backups:

- Preservação do backup mais recente durante a limpeza.
- Preservação do único backup disponível.
- Validação dos metadados associados aos backups.
- Verificação da integridade dos arquivos ZIP.
- Recuperação de configurações inválidas ou corrompidas.
- Bloqueio da limpeza quando as configurações estão inválidas e precisam ser recuperadas.
- Registro de operações, avisos e erros em arquivos de log.

## Melhorias futuras

Funcionalidades consideradas para versões posteriores:

- Interface gráfica para gerenciamento dos backups.
- Refatoração e expansão da arquitetura modular.
- Gerenciamento de armazenamento.
- Novas opções de limpeza segura.
- Suporte a outros formatos de compactação.
- Melhorias na experiência de utilização.

## Status do projeto

**Versão 2.0.1 — Em preparação.**

O Automation Toolkit é um projeto de portfólio desenvolvido para aprofundar conhecimentos em Python, automação de arquivos, organização de módulos, tratamento de exceções, logging, testes automatizados e controle de versão com Git.