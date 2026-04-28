🤖 Suite de Automação Comercial — WhatsApp + Salesforce
Conjunto de ferramentas desenvolvidas em Python para automatizar o fluxo de relacionamento com clientes: disparo de mensagens personalizadas no WhatsApp Web e registro automático de tentativas de contato no Salesforce CRM.
Objetivo: eliminar o trabalho operacional repetitivo do time comercial e concentrar os esforços humanos no que gera resultado — a conversa com o cliente e o fechamento de negócio.

🎯 Problema que resolve
Em uma rotina comercial de alta demanda, o time precisa:

Enviar mensagens personalizadas para dezenas de clientes por dia
Registrar cada contato (ou tentativa) manualmente no Salesforce
Controlar quem já foi abordado e quem ainda está pendente

Feito manualmente, esse processo consome tempo, gera inconsistências no CRM e tira o foco da equipe do que realmente importa.
Esta suite automatiza as etapas 1, 2 e 3 integralmente.

📦 O que está incluído
automacao_wpp_salesforce.py — Disparo WhatsApp + Registro Salesforce
Fluxo completo e integrado para o time comercial:

Lê a planilha de clientes do dia automaticamente via Excel
Filtra apenas os clientes agendados para a data atual
Personaliza a mensagem com o primeiro nome do cliente
Adapta o conteúdo da mensagem conforme o resultado da tentativa de contato (conseguiu falar ou não)
Dispara as mensagens no WhatsApp Web de forma sequencial e automática
Após o envio, acessa o Salesforce e registra o relacionamento para cada cliente
Registra canal correto (WhatsApp ou telefone) e observações por cliente
Gera relatório final no terminal com sucesso e erros por cliente

registro_salesforce.py — Registro de Tentativas no Salesforce
Ferramenta focada no registro em lote no Salesforce, com interface interativa via terminal:

Solicita observação única para aplicar em todos os registros do lote
Permite escolher uma aba específica ou processar todas as abas da planilha
Navega automaticamente entre contas do cliente no Salesforce (com paginação)
Registra tentativa de contato via WhatsApp para cada cliente com Tentativa = 0
Atualiza a planilha automaticamente, marcando Tentativa = 1 após o registro
Gera relatório detalhado com clientes processados e erros


⚙️ Funcionalidades técnicas

Credenciais protegidas via .env — nenhuma informação sensível no código
Selenium com perfil Chrome persistente — mantém sessão logada no WhatsApp Web e Salesforce sem precisar autenticar a cada execução
Parser robusto de nomes de colunas — normaliza acentos e espaços automaticamente, evitando quebras por variação no nome das colunas da planilha
Paginação automática no Salesforce — navega entre múltiplas contas até encontrar a conta correta do cliente
Tratamento de erros por cliente — falha em um cliente não interrompe o processamento dos demais
Relatório final consolidado — lista clientes processados com sucesso e clientes com erro ao final de cada execução


🛠️ Tecnologias utilizadas
BibliotecaUsoseleniumAutomação do WhatsApp Web e Salesforce via browserpandasLeitura e atualização da planilha de clientespython-dotenvProteção de credenciais e caminhos sensíveisopenpyxlGravação de dados de volta na planilha Excelurllib.parseCodificação de mensagens para URL do WhatsApp WebunicodedataNormalização de nomes de colunas com acentos

🚀 Como executar
1. Clone o repositório
bashgit clone https://github.com/YkSouza/automacao-comercial-salesforce.git
cd automacao-comercial-salesforce

2. Instale as dependências
bashpip install selenium pandas python-dotenv openpyxl

3. Configure o arquivo .env
Crie um arquivo .env na raiz do projeto com as seguintes variáveis:
caminho_perfil=C:\Users\seu_usuario\AppData\Google\Chrome\Profile
link_planilha=C:\caminho\para\sua\planilha.xlsx

4. Execute o script desejado
bash# Disparo WhatsApp + registro Salesforce
python automacao_wpp_salesforce.py

# Apenas registro no Salesforce
python registro_salesforce.py

📋 Estrutura esperada da planilha
Para automacao_wpp_salesforce.py

Coluna                Descrição
Nome completo -       Nome do cliente
Tel. com DDD -        Telefone para WhatsApp
Hora de início -      Data/hora do agendamento
Consegui contato -    sim ou não
CPF mascarado -       Identificador para busca no Salesforce
Observações -         Texto livre para registro no CRM


Para registro_salesforce.py

Coluna  -        Descrição
nome  -          Nome do cliente
cpf -            CPF mascarado para busca
conta -          Código da conta no Salesforce
tentativa  -     0 = pendente, 1 = já processado

📌 Contexto de desenvolvimento
Desenvolvido de forma independente para otimizar a rotina de um time comercial em uma corretora de valores.
Antes da automação, o processo de disparo e registro consumia entre 2 e 3 horas diárias do time — tempo dedicado a copiar dados entre planilha, WhatsApp e Salesforce manualmente.
Com a automação em produção, esse tempo foi redirecionado integralmente para atendimento e relacionamento com clientes.

🔒 Segurança
Nenhuma credencial, senha, token ou caminho sensível está presente no código. Todas as informações de acesso são carregadas via variáveis de ambiente (.env), que não é versionado no repositório.

👤 Autor
Ykaro de Souza
LinkedIn · GitHub