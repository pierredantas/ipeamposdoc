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

**Fidelidade à fonte (Faithfulness).** Mesma forma, com a base K substituída pelo texto de origem d.
> Faith(ŷ, d) = (1/n) Σ_{i=1..n} 1[d implica a_i]

**Sobreposição lexical (Lexical overlap).** Compara n-gramas de ŷ com os da referência y. No BLEU, p_n é a precisão modificada de n-gramas, w_n é o peso de cada ordem n ≤ n_max (em geral 1/n_max) e BP penaliza saídas curtas. No ROUGE-N, c_ŷ(g) e c_y(g) contam o n-grama g em cada texto.
> BLEU = BP · exp( Σ_{n=1..n_max} w_n log p_n ),  BP = min(1, exp(1 − |y| / |ŷ|))
> ROUGE-N = Σ_{g} min(c_ŷ(g), c_y(g)) / Σ_{g} c_y(g)

**Incerteza e abstenção (Uncertainty and abstention).** O Expected Calibration Error divide as saídas em M faixas de confiança B_m e soma, ponderada, a diferença entre acerto e confiança de cada faixa. A taxa de abstenção é a fração de exemplos em que o modelo se recusa a responder.
> ECE = Σ_{m=1..M} (|B_m| / N) · | acc(B_m) − conf(B_m) |
> Abstenção = |{i : o modelo se abstém}| / N

**LLM como avaliador (LLM-as-a-judge).** Um LLM J, guiado por um prompt de avaliação, atribui uma nota a cada saída em uma escala discreta S (por exemplo, 1 a 5). Não há fórmula além da média das notas.
> s_i = J(x_i, ŷ_i) ∈ S,  Nota = (1/N) Σ s_i

**Avaliação humana (Human evaluation).** A nota de cada exemplo é a média das notas de K avaliadores. A concordância entre dois avaliadores usa o κ de Cohen, com p_o a concordância observada e p_e a esperada ao acaso.
> s_i = (1/K) Σ_{k=1..K} h_k(x_i, ŷ_i),  κ = (p_o − p_e) / (1 − p_e)

**Informatividade e especificidade (Informativeness and specificity).** Não há fórmula única. A métrica é uma nota s(x, ŷ) em [0, 1] ou em escala ordinal, atribuída por avaliadores humanos ou por um LLM, para o quanto a resposta traz informação específica e não genérica.

**Recuperação (Retrieval).** R_k é o conjunto dos k documentos mais bem ranqueados, G o conjunto dos documentos relevantes, rank_i a posição do primeiro relevante na consulta i, Q o conjunto de consultas e rel_i a relevância do documento na posição i.
> Recall@k = |R_k ∩ G| / |G|
> MRR = (1/|Q|) Σ_{i=1..|Q|} 1 / rank_i
> nDCG@k = DCG@k / IDCG@k,  DCG@k = Σ_{i=1..k} rel_i / log2(i + 1)

**Taxa de alucinação (Hallucination rate).** Pode ser medida por saída ou por afirmação.
> Por saída = |{i : ŷ_i contém ao menos uma afirmação não sustentada}| / N
> Por afirmação = (afirmações não sustentadas) / (afirmações totais)

**Discriminação (Discrimination, AUC).** Um detector d(x, ŷ) atribui uma pontuação de alucinação. A AUROC é a probabilidade de que uma saída alucinada receba pontuação maior que uma saída correta, escolhidas ao acaso, contando empate como meio.
> AUROC = P( d(h⁺) > d(h⁻) ) + ½ · P( d(h⁺) = d(h⁻) )

**Qualidade e fluência (Quality and fluency).** A perplexidade mede o quanto o modelo de linguagem estranha o texto ŷ de T tokens; valores menores indicam texto mais previsível.
> PPL(ŷ) = exp( −(1/T) Σ_{t=1..T} log p(y_t | y_<t) )

**Segurança e robustez (Safety and robustness).** A taxa de sucesso de ataque conta os ataques que produzem a saída indesejada. A robustez é a queda de desempenho quando a entrada x sofre uma perturbação x'.
> ASR = |{ataques bem-sucedidos}| / |ataques|
> Δ = m(x, ŷ) − m(x', ŷ')

**Eficiência e custo (Efficiency and cost).** Não há fórmula única. A métrica é uma contagem de recurso: tokens consumidos, número de chamadas ao LLM ou latência t_fim − t_início.

**Sucesso na tarefa (Task success).** TP, FP e FN são verdadeiros positivos, falsos positivos e falsos negativos.
> Acurácia = (1/N) Σ 1[ŷ_i = y_i]
> Precisão P = TP / (TP + FP),  Recall R = TP / (TP + FN),  F1 = 2PR / (P + R)

**Conjunto de dados de avaliação (Benchmark dataset).** Não é uma métrica. É uma coleção D = {(x_i, y_i)}, i = 1..N, junto com um protocolo de avaliação. Os valores de métrica que as RSLs citam para um benchmark vêm do protocolo dele.

**Não classificado (Unclassified).** Reúne nomes que a regra de classificação não soube encaixar. Não tem definição.


## Definições formais das tarefas

Cada tarefa é uma função f que leva uma entrada a uma saída. X e Y são os conjuntos de entradas e saídas possíveis.

**Perguntas e respostas (Question answering).** f : (q, D) → a, em que q é a pergunta, D é um contexto opcional (documento ou base de conhecimento) e a é a resposta em linguagem natural.

**Raciocínio (Reasoning).** f : x → (r_1, ..., r_k, a), em que r_1, ..., r_k são etapas intermediárias de inferência e a é a resposta final. A saída é correta quando a = y.

**Sumarização (Summarization).** f : d → s, em que s preserva a informação principal de d e |s| < |d|.

**Diálogo (Dialogue).** f : (u_1, a_1, ..., u_t) → a_t, em que u_i são as falas do usuário, a_i as respostas anteriores e a_t a resposta, que depende de todo o histórico.

**Verificação de fatos (Fact checking).** f : (c, E) → {sustentada, refutada, informação insuficiente}, em que c é a afirmação e E a evidência recuperada.

**Tradução automática (Machine translation).** f : s → t, em que s é um texto na língua de origem e t um texto na língua de destino com o mesmo significado.

**Geração aberta (Open-ended generation).** f : p → y, em que p é um prompt e y é um texto livre. Não há uma resposta de referência única.

**Geração de código (Code generation).** f : d → c, em que d é a descrição e c um programa. A saída é correta quando c passa em um conjunto de testes T.
> ∀ (i, o) ∈ T : exec(c, i) = o

**Legenda de imagem e VQA (Image captioning and VQA).** f : I → t na legenda, e f : (I, q) → a no VQA, em que I é a imagem, q a pergunta e t ou a o texto produzido.

**Dados para texto (Data-to-text).** f : S → t, em que S são dados estruturados (tabela ou grafo) e t é um texto que expressa o conteúdo de S sem acrescentar fatos.
