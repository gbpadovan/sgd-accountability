# Accountability - SGD Digital Tools

## Descrição

Este é um projeto que auxilia na **análise das despesas e receitas da venda de e-books** da **sgddigital.business** na **Amazon**.

O projeto realiza o processamento e análise de dados de vendas e receitas provenientes de diferentes plataformas da Amazon, incluindo:

- **Kindle Direct Publishing (KDP)** - Vendas de e-books e livros impressos
- **Audible** - Vendas de audiobooks
- **Amazon Marketing Services (AMS)** - Despesas com publicidade

## Histórico

Este projeto foi realizado em **2022** como parte da iniciativa de análise financeira e accountability da SGD Digital (publicadora de livros independentes na Amazon).

## Funcionalidades

### 1. **accountability_kindle.ipynb**
Análise completa de vendas de e-books e livros impressos através do KDP:
- Importação de relatórios de vendas do KDP
- Análise de vendas por marketplace (Amazon.com, Amazon.co.uk, Amazon.ca, Amazon.com.au)
- Análise de vendas por tipo de livro (e-book vs paperback)
- Cálculo de royalties em USD
- Análise mensal de vendas
- Comparação entre vendas e despesas com publicidade
- Cálculo de lucro líquido por período

### 2. **accountability_audio.ipynb**
Análise de vendas de audiobooks através da plataforma Audible:
- Importação de relatórios mensais da Audible
- Análise de vendas por tipo de royalty (AL, ALC, ALOP)
- Análise por marketplace
- Cálculo de royalties por unidade vendida
- Processamento de dados de vendas diárias e mensais
- Integração com dados de taxas de câmbio

### 3. **accountability_ad_expenses.ipynb**
Gerenciamento e análise de despesas com publicidade:
- Atualização de despesas com anúncios
- Análise de despesas por moeda (USD, GBP, CAD, AUD)
- Cálculo de despesas em USD com conversão de taxas de câmbio
- Análise de ROI (Return on Investment)
- Comparação entre despesas e receitas por período

## Estrutura do Projeto

```
accountability/
├── README.md                          # Este arquivo
├── accountability_kindle.ipynb        # Análise de vendas KDP
├── accountability_audio.ipynb         # Análise de vendas Audible
├── accountability_ad_expenses.ipynb   # Análise de despesas com publicidade
├── akap/                              # Módulo customizado para processamento de dados
├── csv/                               # Arquivos CSV com dados de taxas de câmbio
├── pkl/                               # Arquivos pickle com dados processados
├── cookies/                           # Cookies para autenticação (não versionado)
├── drivers/                           # Drivers do Selenium para web scraping
├── _backup/                           # Backup de arquivos anteriores
├── aud.xlsx                           # Planilha com dados de audiobooks
├── exp.xlsx                           # Planilha com dados de despesas
└── .env                               # Variáveis de ambiente (não versionado)
```

## Tecnologias Utilizadas

- **Python 3.x**
- **Pandas** - Manipulação e análise de dados
- **NumPy** - Operações numéricas
- **Selenium** - Web scraping para coleta de dados
- **Matplotlib** - Visualização de dados
- **Openpyxl/xlrd** - Leitura de arquivos Excel
- **Jupyter Notebook** - Ambiente interativo de análise

## Dados Analisados

### Fontes de Dados
1. **Relatórios KDP** - Baixados manualmente do dashboard do KDP
2. **Relatórios Audible** - Exportados mensalmente da plataforma Audible
3. **Despesas com Publicidade** - Planilhas Excel com dados de gastos em AMS
4. **Taxas de Câmbio** - Coletadas e processadas para conversão de moedas

### Períodos Cobertos
- Dados disponíveis a partir de **julho de 2021**
- Análise mensal de vendas, receitas e despesas
- Conversão de todas as moedas para USD para análise consolidada

## Como Usar

1. **Preparar os dados:**
   - Baixar os relatórios do KDP e Audible
   - Atualizar as planilhas de despesas (aud.xlsx, exp.xlsx)
   - Colocar os arquivos nos diretórios apropriados

2. **Executar os notebooks:**
   - Abrir os notebooks Jupyter em ordem:
     - `accountability_kindle.ipynb`
     - `accountability_audio.ipynb`
     - `accountability_ad_expenses.ipynb`

3. **Interpretar os resultados:**
   - Análises mensais de vendas por marketplace
   - Comparação entre receitas e despesas
   - Cálculo de lucro líquido e ROI

## Principais Métricas

- **Royalties Totais (USD)** - Soma de todas as receitas convertidas para USD
- **Despesas com Publicidade (USD)** - Total de gastos com anúncios
- **Lucro Líquido** - Royalties - Despesas
- **Margem Líquida (%)** - (Lucro Líquido / Royalties) × 100
- **ROI** - Retorno sobre investimento em publicidade

## Notas Importantes

- Os dados de royalties do KDP ficam disponíveis **60 dias após a venda**
- As taxas de câmbio são atualizadas regularmente para conversão precisa
- Todas as análises consolidam dados em **USD** para comparação entre marketplaces
- O projeto utiliza um módulo customizado `akap` para processamento de dados


