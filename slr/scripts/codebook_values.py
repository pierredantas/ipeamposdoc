"""Value lists of codebook_v1.md, shared by the classifier and the calibration sheet."""
SINGLE = {"contribution_type": ["metric", "mitigation", "both", "unclear", "not_reported"],
          "modality": ["text_only", "multimodal", "both"]}
MULTI = {"metric_group": ["factuality", "faithfulness", "informativeness_specificity", "uncertainty_abstention", "other", "unclear", "not_reported"],
         "evaluation_level": ["token", "claim", "response", "unclear", "not_reported"],
         "mitigation_family": ["retrieval_grounding", "verification_correction", "training_decoding", "abstention_refusal", "other", "unclear", "not_reported"],
         "task_type": ["summarization", "question_answering", "open_generation", "dialogue", "data_to_text", "other", "unclear", "not_reported"],
         "model_family": ["gpt", "claude", "gemini_gemma", "llama", "mistral", "qwen", "deepseek", "t5_bart", "other_named", "not_reported"]}
EXCLUSIVE = {"not_reported", "unclear"}
