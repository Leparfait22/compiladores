# etapa2_dfa_completo.py
import csv
from collections import defaultdict, deque
import criar_afnd  # seu módulo que cria NFAs

# === Funções auxiliares ===
def epsilon_closure(transitions, states):
    stack = list(states)
    closure = set(states)
    while stack:
        s = stack.pop()
        for t in transitions[s].get(None, []):
            if t not in closure:
                closure.add(t)
                stack.append(t)
    return closure

def move(transitions, states, symbol):
    result = set()
    for s in states:
        result.update(transitions[s].get(symbol, []))
    return result

# === Conversão NFA -> DFA ===
def nfa_to_dfa(nfa, alphabet, priority_tokens=None):
    if priority_tokens is None:
        priority_tokens = []

    start = frozenset(epsilon_closure(nfa["transitions"], {nfa["start"]}))
    dfa_states = {start: "0"}
    dfa_transitions = {}
    dfa_accepts = {}
    queue = deque([start])
    next_name = 1

    while queue:
        current = queue.popleft()
        current_name = dfa_states[current]
        dfa_transitions[current_name] = {}

        # Determinar token final com prioridade
        final_tokens = [nfa["accepts"][s] for s in current if s in nfa["accepts"]]
        if final_tokens:
            for tok in priority_tokens:
                if tok in final_tokens:
                    dfa_accepts[current_name] = tok
                    break
            else:
                dfa_accepts[current_name] = final_tokens[0]

        # Criar transições para cada símbolo
        for sym in alphabet:
            target = frozenset(epsilon_closure(nfa["transitions"], move(nfa["transitions"], current, sym)))
            if not target:
                dfa_transitions[current_name][sym] = "-"
                continue
            if target not in dfa_states:
                dfa_states[target] = str(next_name)
                queue.append(target)
                next_name += 1
            dfa_transitions[current_name][sym] = dfa_states[target]

    # Adicionar estado de erro
    dfa_transitions["ERROR"] = {sym: "-" for sym in alphabet}

    return dfa_transitions, dfa_accepts

# === Execução principal ===
if __name__ == "__main__":
    # Ler tokens literais do arquivo
    tokens = []
    with open("tokens.txt") as f:
        for line in f:
            tok = line.strip()
            if tok:
                tokens.append((tok, tok))

    # Criar NFAs individuais
    nfas = [criar_afnd.nfa_from_literal(lit, tok) for lit, tok in tokens if tok not in ["id", "num"]]
    nfas.append(criar_afnd.nfa_for_id())      # adiciona ID
    nfas.append(criar_afnd.nfa_for_number())  # adiciona números

    # Combinar em AFND global
    afnd_global = criar_afnd.combine_nfas(nfas)

    # Definir alfabeto
    alphabet = set()
    for trans in afnd_global.transitions.values():
        for sym in trans:
            if sym is not None:
                alphabet.add(sym)

    # Prioridade: literais > id > num
    priority = [tok for tok in afnd_global.accepts.values() if tok not in ["id", "num"]] + ["id", "num"]

    # Construir DFA
    dfa_transitions, dfa_accepts = nfa_to_dfa(
        {
            "start": afnd_global.start,
            "transitions": afnd_global.transitions,
            "accepts": afnd_global.accepts
        },
        alphabet,
        priority_tokens=priority
    )

    # Salvar DFA em CSV
    headers = ["Estado"] + sorted(alphabet) + ["Aceitação"]
    with open("dfa_etapas.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for state, trans in dfa_transitions.items():
            row = ["*" + state if state in dfa_accepts else state]
            for sym in sorted(alphabet):
                row.append(trans.get(sym, "-"))
            row.append(dfa_accepts.get(state, ""))
            writer.writerow(row)

    print("✅ DFA construído e salvo em dfa_etapas.csv")
