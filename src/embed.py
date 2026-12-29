from sentence_transformers import SentenceTransformer
import numpy as np

_model = None

def get_model():
    global _model
    if _model is None:
        try:
            _model = SentenceTransformer("all-MiniLM-L6-v2", local_files_only=True)
        except OSError:
            _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model

def embed_single(text: str) -> np.ndarray:
    model = get_model()
    tokens = model.tokenizer(text, add_special_tokens=False, truncation=False,
                             return_offsets_mapping=True, verbose=False)
    offsets = tokens["offset_mapping"]
    limit = model.max_seq_length - model.tokenizer.num_special_tokens_to_add()
    if len(offsets) <= limit:
        return model.encode([text], normalize_embeddings=True)[0]

    # Keep the final, shorter passage proportional to its share of the document.
    parts, weights = [], []
    for start in range(0, len(offsets), limit):
        section = offsets[start:start + limit]
        parts.append(text[section[0][0]:section[-1][1]])
        weights.append(len(section))
    vectors = model.encode(parts, normalize_embeddings=True)
    mean = np.average(vectors, axis=0, weights=weights)
    return mean / max(np.linalg.norm(mean), 1e-12)
