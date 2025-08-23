from typing import List, Tuple
import json
from .config import load_config, load_config_fast, load_config_hybrid
from .vectorstore import VectorStore
from .graph_store import KnowledgeGraph
from .agents import surveyor, dissident, synthesist, oracle
from .agents import scrutineer
from .report import format_iceberg_report


def _extract_concepts(text: str, max_terms: int = 5) -> List[str]:
    # Simple keyword heuristic: split by non-letters, take unique nouns-like tokens > 5 chars
    import re
    tokens = re.findall(r"[A-Za-z][A-Za-z\-]{4,}", text)
    lowered = [t.lower() for t in tokens]
    uniq: List[str] = []
    for t in lowered:
        if t not in uniq:
            uniq.append(t)
        if len(uniq) >= max_terms:
            break
    return uniq


def quick_chat_mode(query: str, fast: bool, hybrid: bool, verbose: bool) -> str:
    """Fast Q&A using existing components without full protocol"""
    
    # Use existing config loading
    cfg = load_config_hybrid() if hybrid else (load_config_fast() if fast else load_config())
    vs = VectorStore(cfg)
    
    if verbose:
        print("[CHAT] Executing quick research chat mode...")
    
    # Use existing Surveyor for initial research
    consensus = surveyor.run(cfg, vs, query, verbose=verbose)
    
    # Use existing vector store for context
    concepts = _extract_concepts(query)
    context_hits = vs.semantic_search(query, k=5)
    context = [hit.document for hit in context_hits]
    
    # Generate conversational response
    response = _generate_chat_response(query, consensus, context)
    
    if verbose:
        print("[CHAT] Chat response generated")
    
    return response


def _generate_chat_response(query: str, consensus: str, context: List[str]) -> str:
    """Generate conversational response from surveyor output and context"""
    
    # Simple response formatting for chat mode
    response = f"""# Quick Research Chat Response

## Query
{query}

## Answer
{consensus}

## Sources
{chr(10).join([f"- {source}" for source in context[:3]])}

---
*Generated in chat mode - for deeper analysis, use full protocol mode*
"""
    
    return response


def _primary_evidence_level(claims: List[dict]) -> str:
    # Map severity C > B > A; return worst level present
    order = {"A": 1, "B": 2, "C": 3}
    worst = 0
    label = "C"
    for c in claims:
        lvl = str(c.get("evidence_level", "C")).strip().upper().replace("[", "").replace("]", "")[:1]
        score = order.get(lvl, 3)
        if score > worst:
            worst = score
            label = lvl
    return label


def _validate_claims(scrut_json: str, strict: bool) -> Tuple[str, List[dict]]:
    try:
        data = json.loads(scrut_json)
    except Exception:
        if strict:
            raise SystemExit("Evidence strict: Scrutineer JSON invalid")
        return "C", []
    claims = data.get("claims") or []
    if not isinstance(claims, list):
        claims = []
    # Enforce per-claim single evidence_level and at least one citation when strict
    for idx, c in enumerate(claims):
        lvl = c.get("evidence_level")
        cites = c.get("citations") or []
        if strict and (not lvl or not cites):
            raise SystemExit(f"Evidence strict: claim {idx} missing level or citations")
    return _primary_evidence_level(claims), claims


def iceberg_protocol(initial_query: str, fast: bool = False, hybrid: bool = False, verbose: bool = False, evidence_strict: bool = False, domains: List[str] | None = None, mode: str = "deep") -> str:
    # Chat mode routing - bypass full protocol for quick Q&A
    if mode == "chat":
        return quick_chat_mode(initial_query, fast, hybrid, verbose)
    
    cfg = load_config_hybrid() if hybrid else (load_config_fast() if fast else load_config())
    vs = VectorStore(cfg)
    kg = KnowledgeGraph(cfg)

    consensus = surveyor.run(cfg, vs, initial_query, verbose=verbose)
    alternatives = dissident.run(cfg, initial_query, consensus, verbose=verbose)
    synth = synthesist.run(cfg, alternatives, verbose=verbose)

    if verbose:
        print("[STATUS] Executing Layer 3.5: Scrutinizing Claims...")
    scrut_report = scrutineer.run(cfg, synth, verbose=verbose)

    # Validate claims and compute primary evidence
    primary_level, claims = _validate_claims(scrut_report, evidence_strict)

    # Memory read cycle with domain filtering (simple filter by substring)
    concepts = _extract_concepts(initial_query)
    if verbose:
        print("[STATUS] Retrieving relevant memories...")
        print(f"[MEMORY] Extracted concepts: {concepts}")

    prior_list = kg.retrieve_relevant_principles(concepts)

    if verbose:
        print(f"[MEMORY] Retrieved {len(prior_list)} prior principles")
        if prior_list:
            print("[MEMORY] Sample principle:", prior_list[0][:100] + "..." if len(prior_list[0]) > 100 else prior_list[0])
    if domains:
        filtered = []
        for p in prior_list:
            if any(d.lower() in p.lower() for d in domains):
                filtered.append(p)
        prior_list = filtered or prior_list
    prior_block = "\n".join(prior_list)

    if verbose:
        print("[STATUS] Executing Layer 4: Deriving Evidence-Weighted Principle...")
    oracle_input = json.dumps({
        "claims": claims,
        "primary_evidence": primary_level,
        "prior": prior_list,
    })
    principle = oracle.run(cfg, kg, vs, oracle_input, verbose=verbose)

    # Code Generation with Weaver Agent (now default behavior)
    generated_code = None
    try:
        from .agents import weaver
        if verbose:
            print("[WEAVER] Generating code from principle...")
        generated_code = weaver.run(cfg, principle, verbose=verbose)

        if verbose and generated_code:
            print(f"\n{'='*60}")
            print("🤖 GENERATED CODE:")
            print(f"{'='*60}")
            print(generated_code)
            print(f"{'='*60}\n")
        elif verbose:
            print("[WEAVER] No code generated")

    except ImportError as e:
        if verbose:
            print(f"[WEAVER] Import error: {e}")
    except Exception as e:
        if verbose:
            print(f"[WEAVER] Code generation failed: {e}")
    
    # Knowledge Synthesis with Scribe Agent (complementary to Weaver)
    generated_knowledge = None
    try:
        from .agents import scribe
        if verbose:
            print("[SCRIBE] Generating knowledge synthesis...")
        generated_knowledge = scribe.run(cfg, principle, verbose=verbose)

        if verbose and generated_knowledge:
            print(f"\n{'='*60}")
            print("📚 GENERATED KNOWLEDGE:")
            print(f"{'='*60}")
            print(generated_knowledge)
            print(f"{'='*60}\n")
        elif verbose:
            print("[SCRIBE] No knowledge generated")

    except ImportError as e:
        if verbose:
            print(f"[SCRIBE] Import error: {e}")
    except Exception as e:
        if verbose:
            print(f"[SCRIBE] Knowledge generation failed: {e}")
    
    # Return the discovered principle
    return principle

    # Emergence Intelligence Detection (non-breaking addition)
    try:
        from .emergence_detector import EmergenceDetector
        from .intelligence_feed import IntelligenceFeed
        from .training_data_generator import TrainingDataGenerator
        
        # Initialize emergence detection system
        emergence_detector = EmergenceDetector()
        intelligence_feed = IntelligenceFeed(cfg.data_dir)
        training_generator = TrainingDataGenerator(cfg.data_dir)
        
        # Process emergence intelligence
        emergence_intel = emergence_detector.process(principle, claims, primary_level)
        if emergence_intel:
            if verbose:
                print(f"[EMERGENCE] Detected emergence score: {emergence_intel['emergence_score']:.2f}")
                print(f"[EMERGENCE] Type: {emergence_intel['emergence_type']}")
            
            # Send to intelligence feed
            intelligence_feed.send(emergence_intel)
            
            # Generate training data
            training_data = training_generator.generate_training_data(emergence_intel)
            
            if verbose:
                print(f"[EMERGENCE] Generated training examples: {len(training_data['supervised_learning'])}")
                
    except ImportError:
        # Emergence detection not available, continue normally
        pass
    except Exception as e:
        # Emergence detection failed, continue normally
        if verbose:
            print(f"[EMERGENCE] Detection failed: {e}")

    # Optional: enforce framing mapping post-hoc when strict (best-effort parsing)
    if evidence_strict:
        try:
            pdata = json.loads(principle)
            framing = str(pdata.get("framing") or "").lower()
            if primary_level == "A" and framing != "conclusion":
                raise SystemExit("Evidence strict: framing must be Conclusion for A-level evidence")
            if primary_level == "B" and framing != "theory":
                raise SystemExit("Evidence strict: framing must be Theory for B-level evidence")
            if primary_level == "C" and framing != "hypothesis":
                raise SystemExit("Evidence strict: framing must be Hypothesis for C-level evidence")
        except SystemExit:
            raise
        except Exception:
            raise SystemExit("Evidence strict: unable to parse Oracle JSON for framing validation")

    if verbose:
        print("[STATUS] Committing principle to persistent memory...")
    kg.save_principle(principle, concepts=concepts, scrutineer_json=scrut_report)

    report = format_iceberg_report(consensus, alternatives, synth, principle)
    if verbose:
        print("[Report] Complete")
    return report
