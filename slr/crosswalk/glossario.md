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
