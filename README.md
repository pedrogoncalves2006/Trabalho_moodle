# MANUAL DE UTILIZAÇÃO – CALENDÁRIO UNISC PARA EXCEL

## 1. Objetivo

Este projeto automatiza a exportação do calendário acadêmico da UNISC para uma planilha Excel formatada. O processo é realizado através da abertura automática do portal, exportação do arquivo ICS, leitura dos eventos e geração de uma planilha organizada por prioridade.

O projeto é composto pelos seguintes arquivos:

* `calendario.py` – Script principal responsável pela automação e geração da planilha.
* `vermouse.py` – Ferramenta auxiliar para descobrir coordenadas da tela.
* `requirements.txt` – Lista de dependências necessárias para execução.

---

# 2. Instalação

## 2.1 Instalação das dependências

Abra um terminal na pasta do projeto e execute:

```bash
pip install -r requirements.txt
```

Caso utilize Linux com Python 3:

```bash
pip3 install -r requirements.txt
```

Se o arquivo de requisitos não estiver disponível, instale manualmente:

```bash
pip install pyautogui pandas openpyxl icalendar
```

---

# 3. Estrutura de Pastas

O script utiliza duas pastas principais:

* Pasta para aguardar o download do arquivo ICS.
* Pasta para salvar a planilha Excel gerada.

As configurações encontram-se no início do arquivo `calendario.py`.

Exemplo:

```python
PASTA_AGUARDAR_ICS = r"/home/pedro/Downloads/projeto/pasta_ics"
PASTA_SAIDA        = r"/home/pedro/Downloads/projeto/pasta_tabelas"
```

### Exemplo para Linux

```python
PASTA_AGUARDAR_ICS = r"/home/usuario/Downloads/ics"
PASTA_SAIDA        = r"/home/usuario/Downloads/planilhas"
```

### Exemplo para Windows

```python
PASTA_AGUARDAR_ICS = r"C:\Users\Usuario\Downloads\ics"
PASTA_SAIDA        = r"C:\Users\Usuario\Downloads\planilhas"
```

---

# 4. Configuração do Portal

O endereço utilizado para exportação do calendário é definido pela variável:

```python
URL_PORTAL = "https://portalvirtual.unisc.br/moodle/calendar/export.php?"
```

Caso a instituição altere o endereço da página de exportação, basta substituir a URL pelo novo endereço.

Exemplo:

```python
URL_PORTAL = "https://novoportal.exemplo.com/calendario"
```

---

# 5. Utilização do Vermouse

## 5.1 Finalidade

O arquivo `vermouse.py` serve para identificar as coordenadas exatas do cursor do mouse na tela.

Essas coordenadas são utilizadas pelo script principal para realizar os cliques automáticos nos elementos da página.

---

## 5.2 Execução

Abra um terminal e execute:

```bash
python vermouse.py
```

Será exibida a mensagem:

```text
Você tem 5 segundos para posicionar o mouse...
```

Após esse período, o programa começará a monitorar a posição do cursor.

Exemplo de saída:

```text
X: 749   Y: 1065
```

Sempre que o cursor for movimentado, as coordenadas serão atualizadas.

Para encerrar o programa:

```text
Ctrl + C
```

---

# 6. Configuração dos Cliques Automáticos

Dentro da função responsável pela exportação existem os comandos:

```python
clicar(749, 1065, "Todos os eventos")
clicar(746, 1065, "Período")
clicar(678, 605, "Exportar")
```

Cada par de números representa:

```text
(X, Y)
```

Onde:

* X = posição horizontal.
* Y = posição vertical.

Utilize o Vermouse para descobrir os valores corretos na sua tela.

Exemplo:

```python
clicar(820, 990, "Todos os eventos")
clicar(820, 990, "Período")
clicar(700, 580, "Exportar")
```

---

# 7. Ajuste de Tempos

Dependendo da velocidade da conexão ou do computador, pode ser necessário alterar os tempos de espera.

## Tempo de carregamento da página

```python
PAUSA_CARREGAMENTO = 5
```

Exemplo:

```python
PAUSA_CARREGAMENTO = 10
```

---

## Tempo máximo de espera pelo arquivo ICS

```python
TIMEOUT_ICS = 60
```

Exemplo:

```python
TIMEOUT_ICS = 120
```

---

# 8. Execução do Sistema

Após realizar todas as configurações:

```bash
python calendario.py
```

O processo executará automaticamente as seguintes etapas:

1. Criar as pastas necessárias.
2. Abrir o portal da UNISC.
3. Realizar os cliques configurados.
4. Aguardar o download do arquivo ICS.
5. Ler os eventos do calendário.
6. Classificar os eventos por prioridade.
7. Gerar uma planilha Excel formatada.
8. Salvar o arquivo na pasta de saída.

---

# 9. Arquivo Gerado

Ao final da execução será criado o arquivo:

```text
calendario_tratado.xlsx
```

A planilha conterá:

* Data
* Hora
* Tipo do evento
* Título
* Status
* Prioridade
* Dias restantes

Os eventos serão classificados automaticamente como:

* URGENTE
* ATENÇÃO
* TRANQUILO

---

# 10. Solução de Problemas

## O mouse está clicando em locais incorretos

Execute novamente o Vermouse e atualize as coordenadas no arquivo `calendario.py`.

---

## Nenhum arquivo ICS foi encontrado

Verifique:

* Se o download foi concluído corretamente.
* Se o navegador está salvando o arquivo na pasta configurada.
* Se o valor de `TIMEOUT_ICS` é suficiente.

---

## A página não carregou antes dos cliques

Aumente o valor de:

```python
PAUSA_CARREGAMENTO
```

---

## A planilha não foi criada

Verifique:

* Permissões de escrita na pasta de saída.
* Existência das dependências instaladas.
* Mensagens de erro exibidas no terminal.

---

# 11. Fluxo de Utilização

```text
Instalar dependências
        ↓
Configurar pastas
        ↓
Executar Vermouse
        ↓
Capturar coordenadas
        ↓
Atualizar calendario.py
        ↓
Executar calendario.py
        ↓
Baixar ICS
        ↓
Gerar Excel
        ↓
Processo concluído
```
