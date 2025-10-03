from flask import Flask, request, jsonify
import spacy
from spacy.matcher import PhraseMatcher

app = Flask(__name__)
nlp = spacy.load("pt_core_news_lg")

def build_snippet(doc, start_i, end_i, window=6, max_chars=160):
    """
    Gera uma frase curta ao redor da ocorrência:
    - Pega até `window` tokens antes e depois
    - Faz fallback para a sentença inteira
    - Limita a ~max_chars e adiciona reticências se necessário
    """
    span = doc[start_i:end_i]
    # janela por tokens
    left_i = max(0, start_i - window)
    right_i = min(len(doc), end_i + window)
    context = doc[left_i:right_i].text.strip()

    # fallback para sentença se janela ficar muito pequena
    if len(context) < 10:
        context = span.sent.text.strip()

    # limitar tamanho e destacar levemente a ocorrência
    snippet = context
    if len(snippet) > max_chars:
        occ_start = snippet.lower().find(span.text.lower())
        if occ_start == -1:
            snippet = snippet[:max_chars - 1].rstrip() + "…"
        else:
            half = max_chars // 2
            center = occ_start + len(span.text) // 2
            start_c = max(0, center - half)
            end_c = min(len(snippet), start_c + max_chars)
            snippet = (("…" if start_c > 0 else "") +
                       snippet[start_c:end_c].strip() +
                       ("…" if end_c < len(snippet) else ""))
    return snippet

@app.post("/analyze")
def analyze():
    data = request.get_json(force=True, silent=True) or {}

    text = data.get("text", "") or ""
    # Filtra keywords para garantir que sejam strings válidas e não duplicadas
    raw_keywords = data.get("keywords", []) or []
    keywords = sorted(list(set([k.strip() for k in raw_keywords if isinstance(k, str) and k.strip()])), key=str.lower)
    
    options = data.get("options") or {}

    doc = nlp(text)

    use_lemmas = options.get("returnLemmas", True)
    matcher_attr = "LEMMA" if use_lemmas else "LOWER"

    matcher = PhraseMatcher(nlp.vocab, attr=matcher_attr)
    
    # 1. Crie um mapa para associar um ID único de volta à palavra-chave original
    keyword_map = {}
    for kw in keywords:
        # Usamos o hash da palavra-chave como um ID único para o padrão
        pattern_id = str(hash(kw))
        keyword_map[pattern_id] = kw
        patterns = [nlp(kw)] # Usar make_doc é mais eficiente que o pipeline completo
        matcher.add(pattern_id, patterns)

    matches = matcher(doc)

    # 2. Agregue os resultados usando o map
    result_map = {k: [] for k in keywords}
    for match_id, start, end in matches:
        span = doc[start:end]
        
        # Converte o ID do match de volta para a string do ID que criamos
        pattern_id_str = nlp.vocab.strings[match_id]
        
        # Busca a palavra-chave original no nosso mapa
        original_keyword = keyword_map.get(pattern_id_str)

        if original_keyword:
            result_map[original_keyword].append({
                "text": span.text,
                "lemma": span.lemma_,
                "start": span.start_char,
                "end": span.end_char,
                "sent": span.sent.text,
                "snippet": build_snippet(doc, start, end)
            })
    # --- FIM DA LÓGICA CORRIGIDA ---

    # Montar payload final (nenhuma mudança necessária aqui)
    matches_out = []
    total_occ = 0
    found = 0
    for kw, occs in result_map.items():
        if occs:
            found += 1
            total_occ += len(occs)
            matches_out.append({"keyword": kw, "occurrences": occs})

    return jsonify({
        "model": "pt_core_news_lg",
        "matches": matches_out,
        "summary": {
            "totalKeywords": len(keywords),
            "keywordsFound": found,
            "totalOccurrences": total_occ
        }
    })

if __name__ == "__main__":
    # Ex.: FLASK_RUN_PORT=8000 python main.py
    app.run(host="0.0.0.0", port=8000, debug=True)
