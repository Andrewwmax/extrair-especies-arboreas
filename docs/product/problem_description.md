# Descrição do Problema

Este documento é preenchido no INÍCIO absoluto do projeto pela equipe de produto (ou stakeholder). É o principal input para que a IA dispare a esteira SDD (Spec Driven Design).

---

## Título do Produto / Projeto
*Plataforma de Extração Automatizada de Distribuição de Espécies*

## 📌 Visão Geral

A solução proposta consiste em uma plataforma capaz de **converter mapas de distribuição de espécies presentes em materiais científicos (PDFs e imagens)** em **dados geoespaciais estruturados**, prontos para análise, visualização e integração com sistemas GIS.

O sistema automatiza um processo que hoje é **manual, demorado e sujeito a erros**, transformando conteúdo estático (livros, artigos e relatórios) em **ativos digitais de alto valor**.

---

## 🎯 Problema

Grande parte do conhecimento sobre distribuição de espécies no Brasil está disponível apenas em formatos não estruturados, como:

* livros técnicos
* artigos científicos
* documentos em PDF com mapas ilustrativos

Esses mapas:

* não possuem coordenadas explícitas
* não podem ser utilizados diretamente em sistemas geográficos
* exigem interpretação manual por especialistas

👉 Isso limita o uso desses dados em:

* análises ambientais
* planejamento territorial
* pesquisa científica
* aplicações de geotecnologia

---

## 💡 Solução

A plataforma realiza automaticamente:

### 1. 📥 Ingestão de Dados

* Leitura de arquivos PDF e imagens em alta resolução
* Extração e padronização das imagens dos mapas

### 2. 🧠 Identificação Inteligente do Mapa

* Detecção automática da área do mapa dentro da página
* Separação de elementos irrelevantes (textos, descrições)

### 3. 🌍 Georreferenciamento Automático

* Reconhecimento do contorno do Brasil
* Alinhamento com bases cartográficas oficiais
* Conversão da imagem em um sistema de coordenadas reais (latitude/longitude)

### 4. 📍 Extração de Ocorrências

* Identificação automática dos pontos de ocorrência (ex: círculos verdes)
* Conversão de cada ponto em coordenadas geográficas precisas

### 5. 🧩 Geração de Áreas de Influência

* Criação de buffers geográficos (ex: raio de 100 km)
* Representação espacial mais robusta da distribuição da espécie

### 6. 💾 Exportação para GIS

* Geração de arquivos compatíveis com ferramentas como QGIS e ArcGIS
* Formatos:

  * GeoPackage (GPKG)
  * GeoJSON

---

## 🏗️ Arquitetura da Solução

A plataforma é baseada em um pipeline modular de processamento:

* cada etapa é independente
* permite reprocessamento seletivo
* facilita escalabilidade e evolução futura

### Fluxo simplificado:

```mermaid
flowchart LR

A[PDF / Imagem] --> B[Extração do Mapa]
B --> C[Georreferenciamento]
C --> D[Detecção de Pontos]
D --> E[Processamento Geoespacial]
E --> F[Exportação GIS]
```

---

## ⚙️ Diferenciais Técnicos

* ✔ Processamento automatizado de mapas sem coordenadas explícitas
* ✔ Uso de visão computacional para identificação de padrões visuais
* ✔ Integração com padrões GIS (EPSG:4326, GeoPackage)
* ✔ Pipeline modular e escalável
* ✔ Possibilidade de validação e ajuste manual assistido

---

## Assets
Imagens para treinamento e validação:

- relative_path: especies_arboreas/2
- as imagens estarão em formato .png

* Todas as imagens estão em especies_arboreas/ com os subpaths 1, 2, 3, 4, 5

---

## 📊 Benefícios

### 🚀 Produtividade

Reduz drasticamente o tempo de extração de dados (de horas/dias para minutos)

### 🎯 Precisão

Minimiza erros humanos na interpretação de mapas

### 🔄 Reutilização de Dados

Transforma acervos científicos em bases digitais reutilizáveis

### 🌐 Integração

Permite uso direto em:

* QGIS
* ArcGIS
* APIs geoespaciais
* aplicações web

---

## 🧪 Aplicações

* Estudos de biodiversidade
* Monitoramento ambiental
* Planejamento territorial
* Modelagem ecológica
* Sistemas de recomendação ambiental
* Projetos de reflorestamento

---

## 📈 Escalabilidade

A solução foi projetada para evoluir:

* processamento em lote de centenas de mapas
* integração com modelos de IA para melhoria contínua
* adaptação para outros tipos de mapas e regiões

---

## 🔮 Evoluções Futuras

* Interface web para validação visual
* API para integração com outros sistemas
* Aprendizado automático para adaptação a novos estilos de mapa
* Expansão para outros países e biomas

---

## 🧠 Conclusão

A plataforma propõe transformar um problema clássico de geotecnologia — a extração manual de dados de mapas — em um processo **automatizado, escalável e confiável**.

Ela conecta diretamente:
👉 conhecimento científico
👉 processamento computacional
👉 aplicações práticas no mundo real

resultando em uma solução com alto potencial técnico e impacto real.