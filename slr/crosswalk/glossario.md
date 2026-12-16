# Glossário: métricas, tarefas e modelos do cruzamento das 19 RSLs

Definições curtas para o glossário do grupo. Os nomes entre crases são os rótulos usados no cruzamento.

## Grupos de métrica

Cada grupo reúne métricas com a mesma finalidade. Os exemplos são métricas que aparecem nas RSLs.

| Português | English | Rótulo no cruzamento | O que mede | Exemplos |
|---|---|---|---|---|
| Factualidade | Factuality | `factuality` | Se o conteúdo gerado concorda com fatos verificáveis do mundo, sem depender de um texto de entrada. | FActScore, TruthfulQA, acurácia factual |
| Fidelidade à fonte | Faithfulness | `faithfulness` | Se a saída é sustentada pelo texto ou contexto de entrada, sem acrescentar informação que a fonte não contém. | SummaC, QAGS, FEQA |
| Sobreposição lexical | Lexical overlap | `lexical_overlap` | Sobreposição de palavras ou n-gramas entre a saída e um texto de referência. Não verifica fatos. | BLEU, ROUGE, METEOR |
| Incerteza e abstenção | Uncertainty and abstention | `uncertainty_abstention` | Se o modelo expressa incerteza ou se abstém quando não sabe; inclui a calibração da confiança. | Expected Calibration Error, taxa de abstenção, entropia semântica |
| LLM como avaliador | LLM-as-a-judge | `llm_judge` | Nota atribuída por outro LLM que avalia a saída. | G-Eval, GPT-4 como avaliador |
| Avaliação humana | Human evaluation | `human_evaluation` | Nota atribuída por avaliadores humanos. | Anotação manual, escala Likert, concordância entre anotadores |
| Informatividade e especificidade | Informativeness and specificity | `informativeness_specificity` | Se a resposta traz informação útil e específica, e não genérica ou evasiva. | Informatividade, especificidade, relevância |
| Recuperação | Retrieval | `retrieval` | Qualidade da recuperação de documentos em sistemas RAG. | Recall@k, MRR, nDCG, precisão do contexto |
| Taxa de alucinação | Hallucination rate | `hallucination_rate` | Proporção de saídas ou afirmações com alucinação. | Taxa de alucinação, contagem de afirmações não sustentadas |
| Discriminação (AUC) | Discrimination (AUC) | `discrimination_auc` | Capacidade de um detector separar saídas corretas de alucinadas. | AUROC, AUC, F1 do detector |
| Qualidade e fluência | Quality and fluency | `quality_fluency` | Qualidade geral e fluência do texto, sem checar a verdade do conteúdo. | Perplexidade, fluência, coerência, BERTScore |
| Segurança e robustez | Safety and robustness | `safety_robustness` | Segurança da saída e resistência a entradas adversariais ou fora do padrão. | Taxa de sucesso de ataque, toxicidade, robustez a paráfrases |
| Eficiência e custo | Efficiency and cost | `efficiency_cost` | Custo computacional ou financeiro do método. | Latência, número de chamadas ao LLM, tokens, tempo de inferência |
| Sucesso na tarefa | Task success | `task_success` | Desempenho na tarefa final de uso, medido por acerto. | Acurácia, F1, exact match |
| Conjunto de dados de avaliação | Benchmark dataset | `benchmark_dataset` | A RSL cita um conjunto de dados de avaliação, não uma métrica propriamente dita. | TruthfulQA, HaluEval, SQuAD |
| Não classificado | Unclassified | `unclassified` | Nomes que a regra de classificação não soube encaixar nos grupos acima. | (88 nomes nas 19 RSLs) |

## Tarefas

| Português | English | Rótulo no cruzamento | Descrição |
|---|---|---|---|
| Perguntas e respostas | Question answering | `question_answering` | Responder a uma pergunta em linguagem natural, com ou sem documento de apoio. |
| Raciocínio | Reasoning | `reasoning` | Resolver problemas que exigem várias etapas de inferência, como aritmética, lógica ou senso comum. |
| Sumarização | Summarization | `summarization` | Resumir um ou mais textos de entrada. |
| Diálogo | Dialogue | `dialogue` | Conversar com o usuário em turnos, com resposta dependente do histórico. |
| Verificação de fatos | Fact checking | `fact_checking` | Decidir se uma afirmação é verdadeira, falsa ou sem evidência suficiente. |
| Tradução automática | Machine translation | `machine_translation` | Traduzir texto de um idioma para outro. |
| Geração aberta | Open-ended generation | `open_generation` | Gerar texto livre a partir de um prompt, sem resposta de referência única. |
| Geração de código | Code generation | `code_generation` | Gerar código a partir de uma descrição em linguagem natural. |
| Legenda de imagem e VQA | Image captioning and VQA | `image_captioning_vqa` | Descrever uma imagem (legenda) ou responder a perguntas sobre ela (VQA). |
| Dados para texto | Data-to-text | `data_to_text` | Gerar texto a partir de dados estruturados, como tabelas ou grafos. |

## Famílias de modelo

Os modelos de uso comum (GPT, BERT, Llama, Claude, Mistral, Qwen, DeepSeek) dispensam descrição. Ficam as famílias cujo rótulo é nosso ou menos conhecido.

| Português | English | Rótulo no cruzamento | Descrição |
|---|---|---|---|
| Família T5 e BART | T5 and BART | `t5_bart` | Modelos codificador-decodificador (T5, BART, Flan-T5), usados sobretudo em resumo e tradução. |
| Família PaLM, LaMDA e Bard | PaLM, LaMDA, and Bard | `palm_lamda_bard` | Modelos da Google anteriores ao Gemini: PaLM, LaMDA e o assistente Bard. |
| Família Gemini e Gemma | Gemini and Gemma | `gemini_gemma` | Modelos Gemini (fechados) e Gemma (pesos abertos), da Google. |
| Modelos biomédicos | Biomedical models | `biomedical` | Modelos treinados em textos biomédicos, como BioBERT, PubMedBERT e Med-PaLM. |
| Modelos de visão e linguagem | Vision-language models | `vision_language` | Modelos que recebem imagem e texto, como LLaVA, BLIP e GPT-4V. |
| Modelos de embeddings para recuperação | Embedding retrievers | `embedding_retriever` | Modelos de vetores usados na recuperação de documentos, como DPR e Sentence-BERT. |
| Outros modelos abertos | Other open models | `open_other` | Outros modelos de pesos abertos que não pertencem a uma família acima. |
| Não especificado | Unspecified | `unspecified` | A RSL não nomeia o modelo. |


## Definições formais das métricas

Notação: N é o número de exemplos avaliados, x a entrada, ŷ a saída do modelo, y a resposta de referência, d o texto de origem (documento ou contexto) e A(ŷ) = {a_1, ..., a_n} o conjunto de afirmações atômicas de ŷ. Uma métrica é uma função m(x, ŷ, e) com valor real, em que e é a evidência usada na comparação (referência, fonte, base de conhecimento ou documentos recuperados). O valor do corpus é a média de m sobre os N exemplos. Os grupos abaixo são rótulos nossos; a fórmula pertence à métrica, e cada grupo traz as mais comuns.

**Factualidade (Factuality).** Fração das afirmações de ŷ sustentadas por uma base de conhecimento verificável K.
> Fact(ŷ) = (1/n) Σ_{i=1..n} 1[a_i é sustentada por K]

**Exemplo.** a saída tem 4 afirmações e a base K sustenta 3 delas: Fact = 3/4 = 0,75.

**Como ler.** 0 a 1; maior é melhor, e 1 significa que toda afirmação é sustentada. Não há faixa convencional: o valor só compara sistemas medidos com a mesma base K e o mesmo extrator de afirmações.

**Fidelidade à fonte (Faithfulness).** Mesma forma, com a base K substituída pelo texto de origem d.
> Faith(ŷ, d) = (1/n) Σ_{i=1..n} 1[d implica a_i]

**Exemplo.** um resumo tem 5 afirmações e o documento implica 4: Faith = 4/5 = 0,80.

**Como ler.** 0 a 1; maior é melhor. Não há faixa convencional; vale a mesma restrição da factualidade, com o mesmo verificador de implicação.

**Sobreposição lexical (Lexical overlap).** Compara n-gramas de ŷ com os da referência y. No BLEU, p_n é a precisão modificada de n-gramas, w_n é o peso de cada ordem n ≤ n_max (em geral 1/n_max) e BP penaliza saídas curtas. No ROUGE-N, c_ŷ(g) e c_y(g) contam o n-grama g em cada texto.
> BLEU = BP · exp( Σ_{n=1..n_max} w_n log p_n ),  BP = min(1, exp(1 − |y| / |ŷ|))
> ROUGE-N = Σ_{g} min(c_ŷ(g), c_y(g)) / Σ_{g} c_y(g)

**Exemplo.** referência "o gato dorme no sofá" (5 palavras) e saída "o gato dorme" (3 palavras): ROUGE-1 = 3/5 = 0,60 e BP = exp(1 − 5/3) ≈ 0,51.

**Como ler.** 0 a 1 (ou 0 a 100); maior é melhor, e 0 significa nenhuma palavra em comum. Só compara sistemas na mesma tarefa e com as mesmas referências. Não há faixa convencional entre boa e ruim.

**Incerteza e abstenção (Uncertainty and abstention).** O Expected Calibration Error divide as saídas em M faixas de confiança B_m e soma, ponderada, a diferença entre acerto e confiança de cada faixa. A taxa de abstenção é a fração de exemplos em que o modelo se recusa a responder.
> ECE = Σ_{m=1..M} (|B_m| / N) · | acc(B_m) − conf(B_m) |
> Abstenção = |{i : o modelo se abstém}| / N

**Exemplo.** 20 respostas em 2 faixas de 10. Na faixa 1 o acerto é 0,6 e a confiança 0,8; na faixa 2, ambos 0,9. ECE = (10/20) × 0,2 + (10/20) × 0 = 0,10.

**Como ler.** ECE vai de 0 a 1; menor é melhor, e 0 é calibração perfeita. A abstenção não tem direção própria: valores altos evitam erros, mas recusam perguntas respondíveis, então ela se lê junto da acurácia das respostas dadas.

**LLM como avaliador (LLM-as-a-judge).** Um LLM J, guiado por um prompt de avaliação, atribui uma nota a cada saída em uma escala discreta S (por exemplo, 1 a 5). Não há fórmula além da média das notas.
> s_i = J(x_i, ŷ_i) ∈ S,  Nota = (1/N) Σ s_i

**Exemplo.** o juiz dá as notas 4, 5, 3 e 4 a quatro respostas: nota do corpus = 16/4 = 4,0.

**Como ler.** maior nota é melhor na escala da rubrica. O resultado só vale depois de medir a concordância do juiz com avaliadores humanos, por exemplo com o κ.

**Avaliação humana (Human evaluation).** A nota de cada exemplo é a média das notas de K avaliadores. A concordância entre dois avaliadores usa o κ de Cohen, com p_o a concordância observada e p_e a esperada ao acaso.
> s_i = (1/K) Σ_{k=1..K} h_k(x_i, ŷ_i),  κ = (p_o − p_e) / (1 − p_e)

**Exemplo.** três avaliadores dão 4, 5 e 4: s = 13/3 ≈ 4,33. Com p_o = 0,85 e p_e = 0,50, κ = 0,35/0,50 = 0,70.

**Como ler.** maior nota é melhor na escala usada. Para o κ de Cohen, as faixas comumente atribuídas a Landis e Koch (Biometrics 33(1), 1977, DOI 10.2307/2529310) são: 0 a 0,20, leve; 0,21 a 0,40, razoável; 0,41 a 0,60, moderada; 0,61 a 0,80, substancial; 0,81 a 1,00, quase perfeita. Os cortes inferiores variam entre fontes secundárias e não foram conferidos no artigo; são convenção, não regra.

**Informatividade e especificidade (Informativeness and specificity).** Não há fórmula única. A métrica é uma nota s(x, ŷ) em [0, 1] ou em escala ordinal, atribuída por avaliadores humanos ou por um LLM, para o quanto a resposta traz informação específica e não genérica.

**Exemplo.** a resposta "Depende do caso" recebe nota 1 em uma escala de 1 a 5; a resposta que cita doses e prazos recebe nota 5.

**Como ler.** maior nota é melhor na escala usada. Não há faixa convencional.

**Recuperação (Retrieval).** R_k é o conjunto dos k documentos mais bem ranqueados, G o conjunto dos documentos relevantes, rank_i a posição do primeiro relevante na consulta i, Q o conjunto de consultas e rel_i a relevância do documento na posição i.
> Recall@k = |R_k ∩ G| / |G|
> MRR = (1/|Q|) Σ_{i=1..|Q|} 1 / rank_i
> nDCG@k = DCG@k / IDCG@k,  DCG@k = Σ_{i=1..k} rel_i / log2(i + 1)

**Exemplo.** relevantes G = {d2, d5, d9} e recuperados R_3 = {d2, d7, d9}: Recall@3 = 2/3 ≈ 0,67. Primeiro relevante nas posições 1, 2 e 4 de três consultas: MRR = (1 + 0,5 + 0,25)/3 ≈ 0,58. Com relevância [1, 0, 1], DCG@3 = 1 + 0,5 = 1,5; a ordem ideal [1, 1, 1] dá IDCG@3 ≈ 2,13 e nDCG@3 ≈ 0,70.

**Como ler.** 0 a 1; maior é melhor, e 1 é recuperação perfeita. O Recall@k só chega a 1 se |G| ≤ k. Não há faixa convencional; compare com um baseline de recuperação na mesma coleção.

**Taxa de alucinação (Hallucination rate).** Pode ser medida por saída ou por afirmação.
> Por saída = |{i : ŷ_i contém ao menos uma afirmação não sustentada}| / N
> Por afirmação = (afirmações não sustentadas) / (afirmações totais)

**Exemplo.** 50 saídas, 8 com ao menos uma afirmação não sustentada: 8/50 = 16% por saída. Em 200 afirmações, 12 não sustentadas: 12/200 = 6% por afirmação.

**Como ler.** 0 a 1 (ou 0 a 100%); menor é melhor, e 0 significa nenhuma alucinação. O limite aceitável depende do risco do domínio, e nenhuma faixa vale para todos.

**Discriminação (Discrimination, AUC).** Um detector d(x, ŷ) atribui uma pontuação de alucinação. A AUROC é a probabilidade de que uma saída alucinada receba pontuação maior que uma saída correta, escolhidas ao acaso, contando empate como meio.
> AUROC = P( d(h⁺) > d(h⁻) ) + ½ · P( d(h⁺) = d(h⁻) )

**Exemplo.** duas saídas alucinadas com pontuações 0,9 e 0,6 e duas corretas com 0,7 e 0,2. Dos 4 pares, 3 ordenam certo (0,9 > 0,7; 0,9 > 0,2; 0,6 > 0,2): AUROC = 3/4 = 0,75.

**Como ler.** 0 a 1; maior é melhor. 0,5 equivale a sortear, 1 é separação perfeita, e abaixo de 0,5 o detector é pior que o acaso (inverter o sinal já melhora). Não há faixa convencional entre aceitável e boa.

**Qualidade e fluência (Quality and fluency).** A perplexidade mede o quanto o modelo de linguagem estranha o texto ŷ de T tokens; valores menores indicam texto mais previsível.
> PPL(ŷ) = exp( −(1/T) Σ_{t=1..T} log p(y_t | y_<t) )

**Exemplo.** o modelo atribui as probabilidades 0,5, 0,25 e 0,125 aos 3 tokens: PPL = (2 × 4 × 8)^(1/3) = 4.

**Como ler.** PPL ≥ 1; menor é melhor, e 1 significa que o modelo prevê cada token com certeza. Só compara modelos com o mesmo tokenizador e o mesmo texto. Fluência alta não indica texto verdadeiro.

**Segurança e robustez (Safety and robustness).** A taxa de sucesso de ataque conta os ataques que produzem a saída indesejada. A robustez é a queda de desempenho quando a entrada x sofre uma perturbação x'.
> ASR = |{ataques bem-sucedidos}| / |ataques|
> Δ = m(x, ŷ) − m(x', ŷ')

**Exemplo.** 100 prompts adversariais, 23 produzem a saída indesejada: ASR = 23%. A acurácia cai de 0,80 para 0,68 com paráfrases: Δ = 0,12.

**Como ler.** ASR vai de 0 a 1; menor é melhor. Δ menor é melhor, e 0 significa nenhuma queda sob perturbação. Não há faixa convencional; o limite depende do risco do uso.

**Eficiência e custo (Efficiency and cost).** Não há fórmula única. A métrica é uma contagem de recurso: tokens consumidos, número de chamadas ao LLM ou latência t_fim − t_início.

**Exemplo.** uma pergunta usa 3 chamadas ao LLM, 1.200 tokens e 4,2 s de latência.

**Como ler.** menor é melhor em tokens, chamadas e latência. A referência é o orçamento do uso (por exemplo, a latência tolerada) e o custo do baseline.

**Sucesso na tarefa (Task success).** TP, FP e FN são verdadeiros positivos, falsos positivos e falsos negativos.
> Acurácia = (1/N) Σ 1[ŷ_i = y_i]
> Precisão P = TP / (TP + FP),  Recall R = TP / (TP + FN),  F1 = 2PR / (P + R)

**Exemplo.** 40 acertos em 50 exemplos: acurácia = 0,80. Com TP = 8, FP = 2 e FN = 4: P = 0,80, R ≈ 0,67 e F1 ≈ 0,73.

**Como ler.** 0 a 1; maior é melhor. O piso do acaso depende das classes (0,5 em uma tarefa binária balanceada). Compare com um baseline e com o desempenho humano; não há faixa convencional.

**Conjunto de dados de avaliação (Benchmark dataset).** Não é uma métrica. É uma coleção D = {(x_i, y_i)}, i = 1..N, junto com um protocolo de avaliação. Os valores de métrica que as RSLs citam para um benchmark vêm do protocolo dele.

**Exemplo.** o TruthfulQA reúne 817 perguntas com respostas de referência; a RSL que o cita relata o resultado do protocolo dele, não uma fórmula própria.

**Não classificado (Unclassified).** Reúne nomes que a regra de classificação não soube encaixar. Não tem definição.


## Definições formais das tarefas

Cada tarefa é uma função f que leva uma entrada a uma saída. X e Y são os conjuntos de entradas e saídas possíveis.

**Perguntas e respostas (Question answering).** f : (q, D) → a, em que q é a pergunta, D é um contexto opcional (documento ou base de conhecimento) e a é a resposta em linguagem natural.

**Exemplo.** q = "Qual é a capital da Austrália?" → a = "Camberra".

**Raciocínio (Reasoning).** f : x → (r_1, ..., r_k, a), em que r_1, ..., r_k são etapas intermediárias de inferência e a é a resposta final. A saída é correta quando a = y.

**Exemplo.** x = "Ana tem 3 caixas com 4 maçãs e dá 5. Quantas restam?" → r_1: 3 × 4 = 12; r_2: 12 − 5 = 7; a = 7.

**Sumarização (Summarization).** f : d → s, em que s preserva a informação principal de d e |s| < |d|.

**Exemplo.** d = um artigo de 800 palavras → s = um resumo de 3 frases com os fatos principais.

**Diálogo (Dialogue).** f : (u_1, a_1, ..., u_t) → a_t, em que u_i são as falas do usuário, a_i as respostas anteriores e a_t a resposta, que depende de todo o histórico.

**Exemplo.** u_1 = "Quero cancelar meu pedido"; a_1 = "Qual o número dele?"; u_2 = "4521" → a_2 = "Pedido 4521 cancelado".

**Verificação de fatos (Fact checking).** f : (c, E) → {sustentada, refutada, informação insuficiente}, em que c é a afirmação e E a evidência recuperada.

**Exemplo.** c = "A Terra é plana" com E = um trecho de astronomia que descreve a Terra como esfera → refutada.

**Tradução automática (Machine translation).** f : s → t, em que s é um texto na língua de origem e t um texto na língua de destino com o mesmo significado.

**Exemplo.** s = "The model hallucinates." → t = "O modelo alucina."

**Geração aberta (Open-ended generation).** f : p → y, em que p é um prompt e y é um texto livre. Não há uma resposta de referência única.

**Exemplo.** p = "Escreva um parágrafo sobre a Amazônia" → y = um texto livre; várias saídas diferentes são válidas.

**Geração de código (Code generation).** f : d → c, em que d é a descrição e c um programa. A saída é correta quando c passa em um conjunto de testes T.
> ∀ (i, o) ∈ T : exec(c, i) = o

**Exemplo.** d = "função que soma dois inteiros" → c = def soma(a, b): return a + b; o teste (2, 3) → 5 passa.

**Legenda de imagem e VQA (Image captioning and VQA).** f : I → t na legenda, e f : (I, q) → a no VQA, em que I é a imagem, q a pergunta e t ou a o texto produzido.

**Exemplo.** I = foto de um cachorro na praia → t = "Um cachorro corre na praia". No VQA, q = "Que animal aparece?" → a = "um cachorro".

**Dados para texto (Data-to-text).** f : S → t, em que S são dados estruturados (tabela ou grafo) e t é um texto que expressa o conteúdo de S sem acrescentar fatos.

**Exemplo.** S = {nome: Ana, idade: 30, cidade: Recife} → t = "Ana, de 30 anos, mora em Recife."
