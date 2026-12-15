import re,glob,os,csv,sys
S='/private/tmp/claude-502/s/343556957718/scratchpad'
cats={
'task':{
 'summarization':r'summari[sz]ation|summari[sz]ing',
 'question_answering':r'question[- ]answering|\bQA\b|open-domain QA',
 'dialogue':r'dialogue|dialog\b|chatbot|conversational',
 'data_to_text':r'data-to-text|table-to-text|graph-to-text',
 'machine_translation':r'machine translation|\btranslation\b',
 'captioning_vqa':r'image caption|visual question|\bVQA\b|captioning',
 'code_generation':r'code generation|programming',
 'fact_checking':r'fact[- ]check|claim verification|fact verification',
 'rag':r'retrieval[- ]augmented|\bRAG\b',
 'reasoning':r'mathematical reasoning|math word|multi-hop|chain[- ]of[- ]thought',
 'medical_clinical':r'clinical|medical|healthcare|patient',
 'legal':r'\blegal\b|\blaw\b',
},
'metric':{
 'factuality_FActScore':r'FActScore|FactScore|atomic fact',
 'factuality_TruthfulQA':r'TruthfulQA',
 'factuality_FEVER':r'\bFEVER\b',
 'faithfulness_NLI':r'\bNLI\b|entailment',
 'faithfulness_RAGAS':r'RAGAS|\bARES\b|context relevance|answer relevance|faithfulness score',
 'faithfulness_SummaC_FactCC':r'SummaC|FactCC|QAFactEval|FEQA|\bQAGS\b',
 'uncertainty_entropy':r'semantic entropy|token probabilit|\blogit',
 'uncertainty_calibration':r'\bECE\b|calibration|calibrated|abstention|uncertainty',
 'SelfCheckGPT':r'SelfCheckGPT',
 'lexical_BLEU_ROUGE':r'\bBLEU\b|\bROUGE\b|\bMETEOR\b',
 'BERTScore':r'BERTScore',
 'EM_F1':r'exact match|\bF1\b|\bAUROC\b|\bAUC\b',
 'LLM_as_judge':r'LLM[- ]as[- ]a[- ]judge|LLM-based evaluat|GPT-4 as (a )?judge|judge model',
 'human_eval':r'human evaluat|human annotat|human judg|inter-annotator|Cohen|Krippendorff',
 'benchmark_HaluEval':r'HaluEval',
 'benchmark_POPE_MSCOCO':r'\bPOPE\b|MSCOCO|\bCHAIR\b',
},
'model':{
 'gpt':r'\bGPT[- ]?\d|ChatGPT|\bGPT\b|\bo1\b|\bo3\b',
 'claude':r'\bClaude\b',
 'gemini_gemma':r'\bGemini\b|\bGemma\b',
 'llama':r'\bLlama|\bLLaMA|\bLLAMA',
 'mistral':r'\bMistral|\bMixtral',
 'qwen':r'\bQwen',
 'deepseek':r'DeepSeek',
 't5_bart':r'\bT5\b|\bBART\b|\bFlan',
 'bert_family':r'\bBERT\b|RoBERTa|DeBERTa|BioBERT|ClinicalBERT',
 'palm_bard':r'\bPaLM|\bBard\b',
 'vicuna_alpaca':r'Vicuna|Alpaca',
 'falcon_opt_bloom':r'\bFalcon\b|\bOPT\b|\bBLOOM\b',
 'vlm_llava':r'LLaVA|MiniGPT|InstructBLIP|\bVLM',
}}
rows=[]
for grp,d in (('own7',f'{S}/own7'),('group19',f'{S}/group19')):
    for f in sorted(glob.glob(d+'/*.txt')):
        t=open(f,errors='ignore').read()
        r={'set':grp,'paper':os.path.basename(f)[:-4],'chars':len(t)}
        for c,dd in cats.items():
            for k,p in dd.items():
                r[f'{c}:{k}']=len(re.findall(p,t,re.I if k in('summarization','question_answering','dialogue','data_to_text','machine_translation','captioning_vqa','code_generation','fact_checking','rag','reasoning','medical_clinical','legal','LLM_as_judge','human_eval') else 0))
        rows.append(r)
keys=list(rows[0].keys())
with open(f'{S}/matrix.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,keys);w.writeheader();w.writerows(rows)
print(len(rows))
